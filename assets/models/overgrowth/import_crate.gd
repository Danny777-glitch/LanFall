@tool
extends EditorScenePostImport

func _post_import(scene: Node) -> Object:
    for part in scene.find_children("*", "MeshInstance3D", true, false):
        var material: StandardMaterial3D = part.mesh.surface_get_material(0)
        material.vertex_color_use_as_albedo = true
    return scene
