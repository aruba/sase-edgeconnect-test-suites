
from .report import TabReport

class OutoforderPacketsTrends(TabReport):
    """
    Load out of order packets trends from UI
    """
    def __init__(self):
        super(OutoforderPacketsTrends, self).__init__()
        self.el = self.be.el['gms_outof_order_packets_trends']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_trends'],10)]
