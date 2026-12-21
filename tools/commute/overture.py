# Downloads Overture Maps data for the Commute Mo area (only the row groups inside the bounding box, read straight from S3).
# Usage: python3 -I tools/commute/overture.py OUT_DIR [RELEASE]   (needs pyarrow; RELEASE defaults to 2026-12-16.0)
# Writes places, segments (named streets), buildings (named only), infra, land_use and divareas (for the region) parquet files for tools/commute/search.py.
import os, sys, time
import pyarrow as pa, pyarrow.compute as pc, pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.parquet as pq
out = sys.argv[1]; rel = sys.argv[2] if len(sys.argv) > 2 else '2026-12-16.0'
X0, X1, Y0, Y1 = 120.4, 121.7, 13.85, 15.5  # Metro Manila, Bulacan, Pampanga, Cavite, Laguna, Rizal
proxy = os.environ.get('HTTPS_PROXY')
s3 = fs.S3FileSystem(anonymous=True, region='us-west-2', proxy_options=proxy, connect_timeout=30, request_timeout=120) if proxy else fs.S3FileSystem(anonymous=True, region='us-west-2')
box = (ds.field('bbox', 'xmin') >= X0) & (ds.field('bbox', 'xmax') <= X1) & (ds.field('bbox', 'ymin') >= Y0) & (ds.field('bbox', 'ymax') <= Y1)
JOBS = [
    ('places', 'place', 'places', ['id', 'names', 'confidence', 'basic_category', 'bbox', 'operating_status']),
    ('transportation', 'segment', 'segments', ['id', 'names', 'class', 'subtype', 'bbox']),
    ('buildings', 'building', 'buildings', ['id', 'names', 'class', 'subtype', 'bbox']),
    ('base', 'infrastructure', 'infra', ['id', 'names', 'class', 'subtype', 'bbox']),
    ('base', 'land_use', 'landuse', ['id', 'names', 'class', 'subtype', 'bbox']),
    ('divisions', 'division_area', 'divareas', ['id', 'names', 'subtype', 'class', 'region', 'bbox', 'geometry']),
]
os.makedirs(out, exist_ok=True)
for theme, typ, name, cols in JOBS:
    d = ds.dataset(f'overturemaps-us-west-2/release/{rel}/theme={theme}/type={typ}/', filesystem=s3, format='parquet')
    t = time.time(); tabs = []
    for fr in d.get_fragments(filter=box):
        tb = fr.to_table(columns=cols, filter=box)
        tb = tb.filter(pc.is_valid(pc.struct_field(tb['names'], 'primary')))
        if tb.num_rows: tabs.append(tb)
    tb = pa.concat_tables(tabs)
    pq.write_table(tb, os.path.join(out, name + '.parquet'))
    print(name, tb.num_rows, 'named rows', round(time.time() - t), 's', flush=True)
