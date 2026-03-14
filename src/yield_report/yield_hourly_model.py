from datetime import datetime
from pandas import DataFrame
from yaml import safe_load

from src.constants import YIELD_HOURLY_TEMPLATE


class YieldHourlyModel:

    def __init__(self, run_definition, project_definition, hourly_yield, version_tag):
        self._project_definition = project_definition
        self._run_definition = run_definition
        self._kml_record = run_definition.get('build_config', {}).get('kml_record')
        self._hourly_yield = hourly_yield
        self._version_tag = version_tag

    def make(self):
        hourly_yield_df = DataFrame(data=self._hourly_yield['data'], index=self._hourly_yield['index'], columns=self._hourly_yield['columns'])

        with open(YIELD_HOURLY_TEMPLATE, "r", encoding="utf-8") as f:
            template = safe_load(f)

        hourly_yield_fields = self._get_column_fields(template['fields'], hourly_yield_df)
        metadata = self._get_metadata(template['metadata'], self._hourly_yield['index'])

        return {'hourly_results': hourly_yield_fields, 'metadata': metadata}

    def _get_column_fields(self, template, hourly_yield_df):
        hourly_yield_df = self._round_column_values(template, hourly_yield_df)
        hourly_yield_df = self._add_column_headings(template, hourly_yield_df)
        return hourly_yield_df

    def _round_column_values(self, template, hourly_yield_df):
        rounding_mapping = {key: attributes['precision'] for key, attributes in template.items()}
        hourly_yield_df = hourly_yield_df.round(rounding_mapping)
        return hourly_yield_df

    def _add_column_headings(self, template, hourly_yield_df):
        heading_mapping = {key: f"{attributes['description']} [{attributes['unit']}]" for key, attributes in template.items()}
        hourly_yield_df.rename(heading_mapping, axis='columns', inplace=True)
        return hourly_yield_df

    def _get_metadata(self, template, index_date_times):
        metadata_values = self._get_metadata_values(index_date_times)
        metadata = self._format_metadata(template, metadata_values)
        return metadata

    def _get_metadata_values(self, index_date_times):
        min_tmy_year = datetime.strptime(min(index_date_times), "%Y-%m-%d %H:%M:%S").year
        max_tmy_year = datetime.strptime(max(index_date_times), "%Y-%m-%d %H:%M:%S").year

        return {
            'project_name': str(self._project_definition.project_name),
            'iteration_name': self._run_definition.get('tag'),
            'latitude': self._kml_record.get('centroid', {}).get('y'),
            'longitude': self._kml_record.get('centroid', {}).get('x'),
            'altitude': self._kml_record.get('altitude'),
            'timezone': self._kml_record.get('timezone'),
            'radiation_source': self._kml_record.get('radiation_source'),
            'tmy_years': f"{min_tmy_year}-{max_tmy_year}",
        }

    def _format_metadata(self, template, metadata_values):
        metadata = []
        for key, attributes in template.items():
            heading = f"{attributes['description']} [{attributes['unit']}]" if attributes.get('unit') else attributes['description']
            value = round(metadata_values[key], attributes['precision']) if attributes.get('precision') else metadata_values[key]
            metadata.append(f"#{heading}: {value}")
        metadata.append(f"#{self._version_tag}")
        return metadata
