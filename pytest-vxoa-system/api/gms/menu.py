import time
from api.common.basicelement import BasicElement

class Menu(object):
    """
    Load menu from UI
    """
    def __init__(self):
        self.be = BasicElement()
        self.el = self.be.el['gms_main_menu']
    
    def open(self,main_menu, sub_menu, num=1):
        """
        main_menu: Configuration/Maintenance/GMS Administration/Help
        sub_menu: sub menu
        """
        self.be.waitForPageLoad()
        menu_section = self.be.icon(attr=self.el['icon menu'],ignore_hidden=True,comment='Menu').xpath
        self.be.action_chains.move_to_element(self.be.link(ui_name=main_menu,section=menu_section).loc).perform()
        sub_section = self.be.icon(attr='sub',attr_partial=False,ui_name=main_menu,section=menu_section).xpath
        self.be.wait(30).until(self.be.ec.visibility_of_element_located(sub_section))
        if isinstance(sub_menu, str):
            sub_menu_text = sub_menu
            num = 1
        else:
            sub_menu_text = sub_menu[0]
            num = sub_menu[1]
        self.be.link(ui_name=sub_menu_text,section=sub_section,num=num).click(1)
        alarm_pane = self.be.icon(attr=self.be.el['common_element']['icon right_pane'],comment='Alarm Pane',ignore_hidden=True).loc
        self.be.action_chains.move_to_element(alarm_pane).perform()
        self.be.waitForPageLoad()
        time.sleep(3)
