import geopandas as gpd
from shapely.ops import unary_union
import time

def main():
    print("Loading data...")
    start_time = time.time()
    
    # Read straight from zip files. 
    # The default engine 'pyogrio' (or 'fiona') is smart enough to find the .shp inside the single-shp zip.
    districts = gpd.read_file('BEZIRKSGRENZEOGD.zip')
    greenspace = gpd.read_file('OEFFGRUENFLOGD.zip')
    
    print(f"Data loaded in {time.time() - start_time:.2f} seconds.")
    print(f"Districts CRS: {districts.crs}")
    print(f"Greenspace CRS: {greenspace.crs}")
    
    # Ensure they are in the same CRS (should be EPSG:31256 but we ensure it matches districts)
    if districts.crs != greenspace.crs:
        print("CRS mismatch, aligning to districts CRS...")
        greenspace = greenspace.to_crs(districts.crs)

    print("Dissolving green spaces to resolve overlaps...")
    dissolve_start = time.time()
    
    # Fix potentially invalid geometries first
    greenspace['geometry'] = greenspace.geometry.make_valid()
    districts['geometry'] = districts.geometry.make_valid()
    
    # Unary union merges all intersecting geometries into a single geometry (or MultiPolygon)
    # This prevents any double-counting of areas
    merged_greenspace = greenspace.geometry.unary_union
    
    print(f"Dissolved green spaces in {time.time() - dissolve_start:.2f} seconds.")

    print("Calculating intersection and percentages...")
    calc_start = time.time()
    
    green_percentages = []
    
    for idx, row in districts.iterrows():
        district_geom = row.geometry
        district_area = district_geom.area
        
        # Intersect the combined green space with this specific district
        intersection = district_geom.intersection(merged_greenspace)
        green_area = intersection.area
        
        percent = (green_area / district_area) * 100
        green_percentages.append(percent)
        
        # We can print some progress if we want, but districts are usually few (e.g. 23 in Vienna)
        # print(f"District {idx}: {percent:.2f}%")

    print(f"Calculation complete in {time.time() - calc_start:.2f} seconds.")

    # Add the result to the districts dataframe
    districts['green_prc'] = green_percentages
    
    # Check for any values > 100% just in case
    max_percent = districts['green_prc'].max()
    print(f"Max percentage calculated: {max_percent:.2f}%")
    if max_percent > 100.0:
         print("WARNING: Some percentages are over 100%. Check geometry validity or CRS.")

    out_file = 'gruenflaechen_pro_bezirk.gpkg'
    print(f"Saving results to {out_file} ...")
    
    # Specify engine to suppress pyogrio warnings if any, but default is fine
    districts.to_file(out_file, driver="GPKG")
    print("Done!")

if __name__ == "__main__":
    main()
