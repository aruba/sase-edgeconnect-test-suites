from .report import TabReport

class TrafficClassBandwidth(TabReport):
    """
    Load traffice class Bandwidth from UI
    """
    def __init__(self):
        super(TrafficClassBandwidth, self).__init__()
        self.el = self.be.el['gms_traffic_class_bandwidth']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_summary'],6)]
