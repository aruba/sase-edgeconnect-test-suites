from .report import TabReport

class DiscoveredAppliances(TabReport):
    def __init__(self):
        super(DiscoveredAppliances, self).__init__()
        self.el = self.be.el['gms_discovered_appliances']
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_discovered_appliances']]
        self.tb(index=self.el['table hostname'])
