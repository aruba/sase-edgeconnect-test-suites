from .report import TabReport

class AppliancePacketCounts(TabReport):
    """
    Load Appliance Bandwidth Summary from UI
    """
    def __init__(self):
        super(AppliancePacketCounts, self).__init__()
        self.el = self.be.el['gms_appliance_packet_counts']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_packet_count'],1)]
