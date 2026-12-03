from .report import TabReport

class Loss(TabReport):
    """
    Load loss from UI
    """
    def __init__(self):
        super(Loss, self).__init__()
        self.el = self.be.el['gms_loss']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_summary'],7)]
