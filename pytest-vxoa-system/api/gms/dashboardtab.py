from .report import TabReport
from api.common.loaduielements import LoadUIElements

class DashboardTab(TabReport):
    """
    Load Dashboard tab from UI
    """
    def __init__(self):
        super(DashboardTab, self).__init__()
        self.el = self.be.el['gms_dashboard']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_dashboard']]

    def open(self):
        """
        main_menu: Monitoring
        sub_menu: sub image that has checkbox for dashboard tab.
        """
        self.be.waitForPageLoad()
        menu_section = self.be.icon(attr=self.el['icon dash_tab'],ignore_hidden=True).xpath
        self.be.action_chains.move_to_element(self.be.icon(attr=self.el['icon direct_image'],section=menu_section).loc).perform()

    def scrollPage(self, location="end"):
        """
        Scroll page to the Home or the End
        location: home/end
        """
        self.ui = LoadUIElements("ap")
        if location == "home":
            self.ui.keyDown('\ue011')
            self.ui.keyUp('\ue011')
        elif location == "end":
            self.ui.keyDown('\ue010')
            self.ui.keyUp('\ue010')
        
