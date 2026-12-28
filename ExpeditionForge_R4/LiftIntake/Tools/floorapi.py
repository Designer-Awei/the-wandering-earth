from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
def readapi(d):
    assert SITE=='game'
    for k in dir(u):
        if (k.startswith('GeometryScript') and 'Library' in k)or k in ['StaticMesh','DynamicMesh','MeshDescription']:
            cl=getattr(u,k)
            for name in dir(cl):
                if name in ('get_vertex_position','set_vertex_position','get_all_vertex_positions','get_mesh_description','get_all_triangle_ids','get_triangle_indices','get_triangle_positions','get_triangle_material_id','get_all_triangle_material_ids','copy_mesh_from_static_mesh','copy_mesh_to_static_mesh','get_vertex_count','get_all_vertex_ids','append_box','apply_mesh_boolean','set_mesh_per_vertex_positions','get_triangle_count','convert_index_list_to_array','get_triangle_list','select_mesh_elements_by_box','delete_selected_triangles','get_all_triangle_indices','get_triangle_vertices','get_num_triangles','set_vertex_positions','get_triangle_id','append_triangle','append_vertex','delete_triangle','get_all_triangle_ids','get_all_triangle_positions'):
                    d[k+'.'+name]=getattr(cl,name).__doc__
    d['classes']=[k for k in dir(u)if 'GeometryScript' in k and ('CopyMesh' in k or 'MeshRead' in k or 'MeshWrite' in k)]
    stamp('API '+str(len(d)))
run(readapi)