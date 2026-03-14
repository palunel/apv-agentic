

class YieldHourlyDownload:
    def __init__(self, hourly_yield):
        self._hourly_results = hourly_yield['hourly_results']
        self._metadata = hourly_yield['metadata']

    def make(self, file_path):
        with open(file_path, 'w', encoding='utf-8-sig') as f:
            for field in self._metadata:
                f.write(f"{field}\n")
            f.write('\n')
            self._hourly_results.to_csv(f, encoding='utf-8-sig')
