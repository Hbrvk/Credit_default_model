import pandas as pd
import os
import pickle
import numpy as np


month_map = {
    6: 'april',
    5: 'may',
    4: 'june',
    3: 'july',
    2: 'august',
    1: 'september'}


def data_import() -> pd.DataFrame:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(script_dir, 'data', 'default_data.csv')
    df = pd.read_csv(file_path, sep=';')
    return df


def rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_dict = {'PAY_0':'PAY_september',
                   'default payment next month':'default_october'}
    rename_dict |= {f'BILL_AMT{key}':f'BILL_AMT_{value}' for key, value in month_map.items()}
    rename_dict |= {f'PAY_AMT{key}':f'PAY_AMT_{value}' for key, value in month_map.items()}
    rename_dict |= {f'PAY_{key}':f'PAY_{value}' for key, value in month_map.items()}
    df = df.rename(columns=rename_dict)
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df['MARRIAGE'] = df['MARRIAGE'].replace({0: 3})
    df['EDUCATION'] = df['EDUCATION'].replace({
        '0': 4, 
        '5': 4, 
        '6': 4, 
        'university': 2, 
        'graduate': 1})
    for i in month_map.values():
        df[f'PAY_{i}'] = df[f'PAY_{i}'].replace({-2: -1})
    df['EDUCATION'] = df['EDUCATION'].astype(str).str.replace(',', '').astype('int64')
    df['BILL_AMT_september'] = df['BILL_AMT_september'].astype(str).str.replace(',', '').astype('int64')
    df = df[df['AGE'] < 130]
    df = df.drop_duplicates()
    df.index = df['ID']
    return df
    

def cut_quantiles(df: pd.DataFrame) -> pd.DataFrame:
    for i in ['BILL', 'PAY']:
        df[f'{i}_bin'] = pd.qcut(df[f'{i}_AMT_september'], q=10, duplicates='drop')
    df['agg_PAY_bin'] = pd.qcut(df['agg_PAY_AMT'], q=10, duplicates='drop')
    return df


def dummy_columns(df: pd.DataFrame, column: str, column_names: list[str], drop_col: str) -> pd.DataFrame:
    dummy_df = pd.get_dummies(df[column])
    dummy_df.columns = column_names
    dummy_df = dummy_df.drop(columns=drop_col)
    return dummy_df


def group_PAY_status(x: int) -> str:
    if x <= 0:
        return 'good'
    elif x == 1:
        return 'late'
    else:
        return 'defaulted'


def add_dummy_cols(df: pd.DataFrame) -> pd.DataFrame:
    df['PAY_september_str'] = df['PAY_september'].apply(group_PAY_status)
    df['MAX_PAY_status'] = df[[f'PAY_{i}' for i in month_map.values()]].max(axis=1)
    df['MAX_PAY_status'] = df['MAX_PAY_status'].apply(group_PAY_status)
    PAY_cols = [i for i in df.columns if i.startswith('PAY_AMT')]
    BILL_cols = [i for i in df.columns if i.startswith('BILL_AMT')]
    df['agg_PAY_AMT'] = df[PAY_cols].sum(axis=1) / df[BILL_cols].sum(axis=1)
    df = df.replace([np.inf, -np.inf], np.nan)
    df['agg_PAY_AMT'] = df['agg_PAY_AMT'].fillna(1.1)
    df = cut_quantiles(df)
    
    list_to_concat = [
        dummy_columns(df, 'BILL_bin', [f'BILL{i}decile' for i in range(1,11)], 'BILL5decile'),
        dummy_columns(df, 'EDUCATION', ['HIGH', 'UNI', 'GRAD', 'OTHER'], 'OTHER'),
        dummy_columns(df, 'SEX', ['MALE', 'FEMALE'], 'MALE'),
        dummy_columns(df, 'PAY_september_str', ['defaulted', 'good','late'], 'good'),
        dummy_columns(df, 'MARRIAGE', ['MARRIED', 'SINGLE', 'OTHER'], 'SINGLE'),
        dummy_columns(df, 'MAX_PAY_status', ['M_defaulted', 'M_good', 'M_late'], 'M_good'),
        dummy_columns(df, 'agg_PAY_bin', [f'AGG{i}decile' for i in range(1,11)], 'AGG5decile')]
    
    df = pd.concat(objs=list_to_concat + [df[['AGE', 'LIMIT_BAL', 'default_october']]], axis=1)
    return df


def data_pipeline() -> pd.DataFrame:
    df = data_import()
    df = (df
          .pipe(rename_columns)
          .pipe(clean_data)
          .pipe(add_dummy_cols))
    return df


def to_be_melted() -> pd.DataFrame:
    df = data_import()
    df = (df.
          pipe(rename_columns)
          .pipe(clean_data))
    return df


with open('inconsistencies.pkl', 'wb') as f:
    pickle.dump(to_be_melted(), f)

with open('data.pkl', 'wb') as f:
    pickle.dump(data_pipeline(), f)


