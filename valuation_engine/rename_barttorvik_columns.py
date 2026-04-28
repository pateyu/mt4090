import glob
import pandas as pd

def main():
    # Known column mapping based on Barttorvik website
    known_columns = {
        'col_0': 'player_name',
        'col_1': 'team',
        'col_2': 'conf',
        'col_3': 'games',
        'col_4': 'min_pct',
        'col_5': 'ortg',
        'col_6': 'usg_pct',
        'col_7': 'efg_pct',
        'col_8': 'ts_pct',
        'col_9': 'orb_pct',
        'col_10': 'drb_pct',
        'col_11': 'ast_pct',
        'col_12': 'to_pct',
        'col_28': 'porpag',
        'col_31': 'year',
        'col_32': 'pid',
        'col_54': 'mpg',
        'col_59': 'rpg',
        'col_60': 'apg',
        'col_61': 'spg',
        'col_62': 'bpg',
        'col_63': 'ppg'
    }

    files = glob.glob('data/barttorvik_*.csv')
    for file in files:
        print(f"Processing {file}...")
        df = pd.read_csv(file)
        # Rename the columns if they haven't been already
        df = df.rename(columns=known_columns)
        df.to_csv(file, index=False)
        print(f"  Saved with updated headers.")
        
if __name__ == '__main__':
    main()
