# <YOUR_IMPORTS>
import pandas as pd
import dill
import json
import glob
import os
from pathlib import Path
import datetime
from datetime import datetime


def predict():
    #path = os.path.expanduser('~/airflow_hw')  # run from pycharm project
    path = '/opt/airflow/airflow_hw' #run from airflow

    # ...дальше путь внутри папки до модели
    with open(f'{path}/data/models/cars_pipe_202601181957.pkl', 'rb') as file:
        model = dill.load(file)

    predicted_df = pd.DataFrame(columns=['id', 'predict'])  # приготовим пустой датафрейм
    print('predicted_df -', predicted_df)
#############################################################
    def prediction(data_path):
        with open(data_path, 'r') as f: # откроем файл на чтение как f
            data = pd.DataFrame.from_dict([dict(json.load(f))]) # извлечем данные из файла в виде словаря в датафрейм
            print(data)
            y = model.predict(data)[0] # найдем прогноз для этого датафрейма
            predicted_df.loc[len(predicted_df.index)] = [int(data.id), y] # занесем в подготовленный датафрейм результат
#############################################################
    for file_name in os.listdir(f'{path}/data/test'):  # для файлов в папке test
        # prediction(f'/opt/airflow/data/test/' + file_name)  # выполним функцию prediction для каждого файла
        prediction(f'{path}/data/test/' + file_name)  # выполним функцию prediction для каждого файла
    # по окончании перебора всех данных для тестирования сохраним датафрейм в файл csv
    predicted_df.to_csv(f'{path}/data/predictions/predictions_{datetime.now().strftime("%Y%m%d%H%M")}.csv')


if __name__ == '__main__':
    predict()



#if need last model - example code
    # # Найдем последнюю модель
    # import glob
    #
    # models_path = f'{path}/data/models/'
    # model_files = sorted(glob.glob(f'{models_path}/cars_pipe_*.pkl'))
    #
    # if not model_files:
    #     raise FileNotFoundError(f"No model found in {models_path}")
    #
    # latest_model = model_files[-1]
    #
    # with open(latest_model, 'rb') as file:
    #     model = dill.load(file)
