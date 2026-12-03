from .report import TabReport

class HealthmapTab(TabReport):
    """
    Load Healthmap tab from UI
    """
    def __init__(self):
        super(HealthmapTab, self).__init__()
        self.el = self.be.el['gms_health_map']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_health_map']]

    def parseThresholdRest(self, rest_data):
        results = []
        results.append([float(rest_data[0]['configData']['packetLoss']['goodLimit']), float(rest_data[0]['configData']['packetLoss']['okLimit'])])
        results.append([float(rest_data[0]['configData']['latency']['goodLimit']), float(rest_data[0]['configData']['latency']['okLimit'])])
        results.append([float(rest_data[0]['configData']['jitter']['goodLimit']), float(rest_data[0]['configData']['jitter']['okLimit'])])
        results.append([rest_data[0]['configData']['alarm']['critical'], rest_data[0]['configData']['alarm']['major'], rest_data[0]['configData']['alarm']['minor'], rest_data[0]['configData']['alarm']['warning']])
        return results
