import os, re

for root, dirs, files in os.walk('scenes'):
    for f in files:
        if f.endswith('.tscn'):
            p = os.path.join(root, f)
            text = open(p, 'r', encoding='utf-8', errors='ignore').read()
            mats = re.findall(r'(\[sub_resource type="StandardMaterial3D" id="([^"]+)"\][\s\S]*?(?=\n\[|\Z))', text)
            for m, id_m in mats:
                uv = re.search(r'uv1_scale\s*=\s*Vector3\(([^)]+)\)', m)
                tri = 'uv1_triplanar = true' in m
                norm = 'normal_enabled = true' in m
                rough = re.search(r'roughness\s*=\s*([0-9.]+)', m)
                if uv:
                    print(f"{f:<25} | {id_m:<25} | uv1: {uv.group(1):<15} | tri: {tri} | norm: {norm}")
