import pickle
import pandas as pd

month_map = {
    '6': 'april',
    '5': 'may',
    '4': 'june',
    '3': 'july',
    '2': 'august',
    '1': 'september'
}


with open('inconsistencies.pkl', 'rb') as f:
    data = pickle.load(f)


def reform_data(df: pd.DataFrame) -> pd.DataFrame:
    order_of_cols = ['ID', 'VARIABLE', 'april', 'may', 'june', 'july', 'august', 'september']
    df_melted = df.drop(columns=['default_october']).melt(id_vars=['ID'], var_name='Temp_Var', value_name='Value')
    df_melted[['VARIABLE', 'Month_Name']] = df_melted['Temp_Var'].str.extract(r'([A-Za-z_]+)_([a-z]+)')
    df_melted = df_melted.pivot_table(
        index=['ID', 'VARIABLE'],
        columns='Month_Name',
        values='Value').reset_index()
    df_melted = df_melted[order_of_cols]
    right_side_df = df[['ID', 'default_october']].reset_index(drop=True)
    df_melted = df_melted.merge(right_side_df, on='ID', how='left')
    
    return df_melted



print(reform_data(data).head(3))

with open('inconsistent_data.pkl', 'wb') as f:
    pickle.dump(reform_data(data), f)
