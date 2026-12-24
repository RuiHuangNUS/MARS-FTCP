#!/bin/bash
# Compiles the 44 libigl files that plan_manager links, from the sources bundled in the workspace, into one archive.
# usage: build_libigl.sh <workspace>   (replaces the prebuilt lib/*.a of that workspace)
set -euo pipefail
workspace=$1
objects=$(mktemp -d)
files="AABB EPS MshLoader accumarray barycenter basename boundary_facets box_surface_area colon cross
default_num_threads dirname doublearea edge_lengths face_occurrences fast_winding_number increment_ulp
list_to_matrix max_size min_size pad_box pathinfo point_simplex_squared_distance polygon_corners
polygons_to_triangles ray_box_intersect ray_mesh_intersect readMESH readMSH readOBJ readOFF readPLY readSTL
readWRL read_file_binary read_triangle_mesh slice sort sortrows squared_edge_lengths string_utils tinyply
unique_rows volume"
rm -f "$workspace"/lib/*.a
for file in $files; do echo "$file"; done | xargs -P 2 -I{} g++ -std=c++14 -O3 -DNDEBUG -fPIC -w -DIGL_STATIC_LIBRARY \
    -I"$workspace/src/utils/include" -I/usr/include/eigen3 \
    -c "$workspace/src/utils/include/igl/{}.cpp" -o "$objects/{}.o"
ar rcs "$workspace/lib/libigl.a" "$objects"/*.o
rm -r "$objects"
