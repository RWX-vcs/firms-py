import pandas as pd                      # pandas for DataFrames, aliased as pd by convention
from pathlib import Path                 # Path objects for building file paths portably
from datetime import datetime            # used to timestamp the output filenames
 
SOURCE_DIR = Path("raw")                 # folder holding the downloaded FIRMS CSVs
OUTPUT_DIR = Path("output")              # folder the summary files are written to

 
 
def get_file(source):
    df = pd.read_csv(source / "firms_20261208_134517.csv")   # join folder + filename with /, load CSV into a DataFrame
    return df                                                # hand the DataFrame back to main()

def load_all(source):
    frames = []                                          # a list of DataFrames, one per file
    for csv_file in sorted(source.glob("*.csv")):        # oldest first
        df = pd.read_csv(csv_file)                       # read this file
        df["source_file"] = csv_file.name                # tag every row with the file it came from
        frames.append(df)                                # add the tagged DataFrame to the list
    df = pd.concat(frames, ignore_index=True)            # stack them all into one DataFrame.  Without ignore_index=True, every file brings its own index starting at 0, and you'll get repeated row numbers.
    file_size_before_dedupe = len(df)
    df = df.drop_duplicates(subset=["latitude", "longitude", "acq_date", "acq_time", "satellite"],  keep="last")  # dedup on key: 'latitude, longitude, acq_date, acq_time, satellite' - keeping the newest
    file_size_after_dedupe = len(df)
    print("file size before deduplification:", file_size_before_dedupe)
    print("file size after deduplification:", file_size_after_dedupe)
    return df
 
 
def load_inspect(df):
    print(df.shape)                      # (rows, columns) tuple
    print(df.dtypes)                     # data type pandas inferred for each column
    print("# columns:", df.shape[1])     # second item of shape = column count
    print("# rows:", df.shape[0])        # first item of shape = row count
    print("head:\n", df.head(2))         # first 2 rows
    print("tail:\n", df.tail(2))         # last 2 rows
    print(df.describe())                 # count/mean/std/min/quartiles/max for numeric columns
 
 
def fix_time_columns(df):
    df["acquired"] = (df["acq_date"].astype(str)                    # date as text, e.g. 2026-12-07
                      + "T"                                         # ISO-style separator
                      + df["acq_time"].astype(str).str.zfill(4))    # int 132 -> "0132" so hours/minutes line up
    df["acquired"] = pd.to_datetime(df["acquired"],                 # parse the joined string into a real datetime
                                    format="%Y-%m-%dT%H%M",         # pattern describing the input text exactly
                                    utc=True)                       # FIRMS times are UTC, so mark them as such
    print("head:\n", df.head(2))                                    # check the new column looks right
    return df                                                       # return the DataFrame with the new column
 
 
def filter_counts(df):
    print("filter_counts")
    high_conf = df["confidence"] >= 80                     # boolean mask: True where confidence is 80+
    daytime = df["daynight"] == "D"                        # boolean mask: True for daytime passes
    print("high confidence:", high_conf.sum())             # True counts as 1, so sum() = number of matches
    print("daytime only:   ", daytime.sum())
    print("both:           ", (high_conf & daytime).sum()) # & combines masks row by row (AND)
 
 
def group_by_aggregate(df):
    print("group by aggregate")
    summary = (
        df.groupby(["satellite", "daynight"])              # one group per satellite + day/night combination
          .agg(
              count_of_detections=("frp", "count"),        # rows in each group = detections
              average_frp=("frp", "mean"),                 # mean fire radiative power
              maximum_frp=("frp", "max"),                  # strongest detection in the group
              average_confidence=("confidence", "mean"),   # mean detection confidence
          )
          .round(1)                                        # 1 decimal place throughout
    )
    print(summary)
    return summary                                         # new table, not the original df
 
 
def top_ten(df):
    print("top_ten")
    cols = ["acquired", "latitude", "longitude", "frp", "confidence", "satellite"]
    top10 = (
        df[cols]                                           # keep only the columns we want (list inside [])
          .sort_values(by="frp", ascending=False)          # highest FRP first
          .head(10)                                        # first 10 rows after sorting
    )
    print(top10)
    return top10                                           # new table, not the original df
 
 
def confidence_bands(df):
    print("confidence_bands")
    df["confidence_band"] = pd.cut(
        df["confidence"],                                  # column to bin
        bins=[0, 29, 79, 100],                             # edges: (0,29], (29,79], (79,100]
        labels=["low", "nominal", "high"],                 # one label per bin
        include_lowest=True,                               # make the first bin include 0
    )
    band_counts = df["confidence_band"].value_counts().sort_index()  # count per band, ordered low -> high
    print(band_counts)
    return df                                              # return the DataFrame with the new column
 
 
def hot_spot_grid(df):
    print("hot_spot_grid")
    df["lat_cell"] = df["latitude"].round(0)               # snap latitude to whole degrees (new column, original kept)
    df["lon_cell"] = df["longitude"].round(0)              # same for longitude
    cells = df.groupby(["lat_cell", "lon_cell"]).agg(      # one group per 1-degree grid cell
        detections=("frp", "count"),                       # detections in each cell
        total_frp=("frp", "sum"),                          # combined FRP in each cell
    )
    top_cells = cells.nlargest(5, "detections")            # 5 cells with the most detections
    print(top_cells)
    return df                                              # return the DataFrame with the new columns
 
 
def write_outputs(summary, top10, out_dir, timestamp):
    out_dir.mkdir(exist_ok=True)                                           # create folder if missing; no error if it exists
    summary_path = out_dir / f"data_summary_{timestamp}.csv"               # timestamped CSV filename
    summary.to_csv(summary_path)                                           # index kept: satellite/daynight are the index
    top10_path = out_dir / f"top10_detections_{timestamp}.json"            # timestamped JSON filename
    top10.to_json(top10_path, orient="records", date_format="iso", indent=2)  # list of row objects, ISO dates, pretty-printed
    print("written:", summary_path, top10_path)
 
 
def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")   # e.g. 20261209_140512, used in output filenames
    #df = get_file(SOURCE_DIR)                              # step 1: load
    df = load_all(SOURCE_DIR)                              # step 1a:  amendment to load multiple csv files
    load_inspect(df)                                       # step 1: inspect (report only, no return)
    df = fix_time_columns(df)                              # step 2: add 'acquired' datetime
    filter_counts(df)                                      # step 3: counts (report only)
    summary = group_by_aggregate(df)                       # step 4: grouped summary table
    top10 = top_ten(df)                                    # step 5: top 10 by FRP
    df = confidence_bands(df)                              # step 6: add 'confidence_band'
    df = hot_spot_grid(df)                                 # step 7: add grid cells, print top 5
    write_outputs(summary, top10, OUTPUT_DIR, timestamp)   # step 8: save CSV + JSON
 
 
if __name__ == "__main__":                                 # run main() only when executed directly, not when imported
    main()