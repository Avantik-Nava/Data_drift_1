import importlib.util
import time

spec = importlib.util.spec_from_file_location('appmod', 'UI/app.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

start = time.perf_counter()
ref_emb, ref_files, ref_meta = mod.get_embeddings_with_metadata(mod.REF_DIR)
prod_emb, prod_files, prod_meta = mod.get_embeddings_with_metadata(mod.PROD_DIR)
print('load', time.perf_counter() - start)

start = time.perf_counter()
ref_3d, prod_3d, projection_type = mod.create_projection(ref_emb, prod_emb)
print('projection', time.perf_counter() - start)

start = time.perf_counter()
ref_size = mod.summarize_image_sizes(ref_meta)
prod_size = mod.summarize_image_sizes(prod_meta)
drifted = mod.identify_drifted_images(ref_emb, prod_emb, prod_files, prod_meta, ref_size['avg_size_kb'], threshold=0.30)
print('drifted', time.perf_counter() - start)
print('counts', len(ref_files), len(prod_files), len(drifted))
