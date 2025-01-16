"""
A simple data collector that prints all data when the simulation finishes.

"""
import collections
import pandas as pd
import mosaik_api_v3


META = {
    'type': 'event-based',
    'models': {
        'Monitor': {
            'public': True,
            'any_inputs': True,
            'params': [],
            'attrs': [],
        },
    },
}


class CSVCollector(mosaik_api_v3.Simulator):
    def __init__(self):
        super().__init__(META)
        self.eid = None
        self.data = collections.defaultdict(lambda: collections.defaultdict(dict))
        self.step_size = None
        self.time_resolution = None
        self.date_format = None
        self.start_date = None
        self.output_file = None
        self.df = None
        self.nan = None


    def init(self, sid, step_size, time_resolution, start_date,
             date_format='%Y-%m-%d %H:%M:%S', output_file='results.csv',
             nan_rep='NaN'):
        self.step_size = step_size
        self.time_resolution = time_resolution
        self.date_format = date_format
        self.start_date = pd.to_datetime(start_date, format=date_format)
        self.output_file = output_file
        self.nan_representation = nan_rep
        self.df = pd.DataFrame([])

        return self.meta

    def create(self, num, model):
        if num > 1 or self.eid is not None:
            raise RuntimeError('Can only create one instance of CSV Collector.')

        self.eid = 'Monitor'
        return [{'eid': self.eid, 'type': model}]

    def step(self, time, inputs, max_advance):
        current_date = (self.start_date + pd.Timedelta(time * self.time_resolution, unit='seconds'))

        self.data = {'date': current_date}
        for attr, values in inputs.get(self.eid, {}).items():
            for src, value in values.items():
                self.data[f'{src}-{attr}'] = [value]

        
        self.attrs = list(self.data.keys())
        df_data = pd.DataFrame(self.data)
        df_data.set_index('date', inplace=True)


        if time == 0:
            self.df = df_data
            self.df.to_csv(self.output_file,
                           mode='w',
                           header=True,
                           date_format=self.date_format,
                           na_rep=self.nan_representation)
            self.df = pd.DataFrame([])
        elif time > 0:
            self.df = pd.concat([self.df, df_data])
            self.df.to_csv(self.output_file,
                               mode='a',
                               header=False,
                               date_format=self.date_format,
                               na_rep=self.nan_representation)
            self.df = pd.DataFrame([])


        return time + self.step_size

    def finalize(self):
        self.df.to_csv(self.output_file,
                       mode='a',
                       header=False,
                       date_format=self.date_format,
                       na_rep=self.nan_representation)



if __name__ == '__main__':
    mosaik_api_v3.start_simulation(CSVCollector())