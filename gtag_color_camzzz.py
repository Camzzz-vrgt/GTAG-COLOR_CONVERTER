bl_info = {
    "name": "Gorilla Tag Color Converter",
    "author": "Camzzz",
    "version": (1, 4),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar (N) > GTAG tab",
    "description": "Gorilla Tag 0-9 → RGB → HEX color converter with material apply",
    "category": "3D View",
}

import bpy
from bpy.types import Panel, Operator, PropertyGroup
from bpy.props import IntProperty, FloatVectorProperty, PointerProperty

# Gorilla Tag color steps (0-9)
GT_COLOR_STEPS = [0, 28, 57, 85, 113, 142, 170, 198, 227, 255]

def srgb_to_linear(c):
    """Converts an sRGB color component to Linear space for Blender UI/Shaders."""
    if c <= 0.04045:
        return c / 12.92
    else:
        return pow((c + 0.055) / 1.055, 2.4)

def update_preview(props, context):
    # Get the 0.0-1.0 sRGB values
    r_srgb = GT_COLOR_STEPS[props.r_int] / 255.0
    g_srgb = GT_COLOR_STEPS[props.g_int] / 255.0
    b_srgb = GT_COLOR_STEPS[props.b_int] / 255.0
    
    # Convert to Linear so the UI picker displays the correct sRGB color
    props.preview_color = (
        srgb_to_linear(r_srgb),
        srgb_to_linear(g_srgb),
        srgb_to_linear(b_srgb),
        1.0
    )

class GTAG_ColorProperties(PropertyGroup):
    r_int: IntProperty(
        name="Red", default=5, min=0, max=9,
        update=update_preview
    )
    g_int: IntProperty(
        name="Green", default=5, min=0, max=9,
        update=update_preview
    )
    b_int: IntProperty(
        name="Blue", default=5, min=0, max=9,
        update=update_preview
    )

    preview_color: FloatVectorProperty(
        name="Preview",
        subtype='COLOR',
        size=4,
        min=0.0, max=1.0,
        default=(srgb_to_linear(142/255), srgb_to_linear(142/255), srgb_to_linear(142/255), 1.0)
    )

class GT_OT_CopyHex(Operator):
    bl_idname = "gtag.copy_hex"
    bl_label = "Copy HEX"
    bl_description = "Copy the hex code to your clipboard"

    def execute(self, context):
        props = context.scene.gtag_color_props
        hex_str = f"#{GT_COLOR_STEPS[props.r_int]:02X}{GT_COLOR_STEPS[props.g_int]:02X}{GT_COLOR_STEPS[props.b_int]:02X}"
        context.window_manager.clipboard = hex_str
        self.report({'INFO'}, f"Copied {hex_str} to clipboard")
        return {'FINISHED'}

class GT_OT_ApplyToGTagMaterial(Operator):
    bl_idname = "gtag.apply_to_gtag_material"
    bl_label = "Apply to Monke"
    
    def execute(self, context):
        props = context.scene.gtag_color_props
        # Use the already calculated linear color from the preview property
        col_linear = props.preview_color

        obj = context.active_object
        if not obj or not obj.active_material:
            self.report({'WARNING'}, "Select the Monke first!")
            return {'CANCELLED'}

        mat = obj.active_material
        if not mat.use_nodes:
            self.report({'WARNING'}, "Material doesn't use nodes")
            return {'CANCELLED'}

        applied = False
        for node in mat.node_tree.nodes:
            if node.type == 'GROUP' and node.node_tree and "GorillaTagColorShader" in node.node_tree.name:
                if "PrimaryColor" in node.inputs:
                    node.inputs["PrimaryColor"].default_value = col_linear
                    applied = True
                    break

        if applied:
            self.report({'INFO'}, f"Applied GT Color {props.r_int} {props.g_int} {props.b_int}")
        else:
            self.report({'WARNING'}, "Could not find node group")
        return {'FINISHED'}

class GTAG_PT_ColorConverter(Panel):
    bl_label = "Gorilla Tag Color"
    bl_idname = "PT_GTAG_COLOR_CONVERTER"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "GTAG"

    def draw(self, context):
        layout = self.layout
        props = context.scene.gtag_color_props

        layout.label(text="GT Color (0–9)", icon='COLOR')
        col = layout.column(align=True)
        col.prop(props, "r_int", text="R", slider=True)
        col.prop(props, "g_int", text="G", slider=True)
        col.prop(props, "b_int", text="B", slider=True)

        layout.separator()
        layout.label(text="Preview:", icon='RESTRICT_COLOR_ON')
        layout.prop(props, "preview_color", text="")

        box = layout.box()
        hex_str = f"#{GT_COLOR_STEPS[props.r_int]:02X}{GT_COLOR_STEPS[props.g_int]:02X}{GT_COLOR_STEPS[props.b_int]:02X}"
        box.label(text=f"GT: {props.r_int} {props.g_int} {props.b_int}")
        box.label(text=f"HEX: {hex_str}")
        
        layout.operator("gtag.copy_hex")
        layout.operator("gtag.apply_to_gtag_material")

# Registration
classes = (GTAG_ColorProperties, GT_OT_CopyHex, GT_OT_ApplyToGTagMaterial, GTAG_PT_ColorConverter)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.gtag_color_props = PointerProperty(type=GTAG_ColorProperties)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.gtag_color_props

if __name__ == "__main__":
    register()