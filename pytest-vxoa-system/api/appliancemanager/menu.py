from api.common.basicelement import BasicElement
import time

class Menu(object):
    """
    Appliance manager menu
    """
    def __init__(self, chains):
        """
        chains: list of menu->submenu->subsubmenu 
                e.g. ["Configuration", "Networking", "Interfaces"]
        """
        self.menuchains = chains
        self.be = BasicElement()

    def select(self):
        """
        Select one menu
        """
        self.be.waitForPageLoad()
        menu_section = self.be.icon(attr=self.be.el['vxoa_common_element']['icon menu'],ignore_hidden=True,comment='Menu').xpath
        if len(self.menuchains) == 1:
            sub_section = menu_section
        else:
            for i in range(3):
                try:
                    site_header = self.be.icon(attr=self.be.el['vxoa_common_element']['icon site_header'],ignore_hidden=True,comment='Site Header')
                    self.be.action_chains.move_to_element(site_header.loc).perform()
                    self.be.action_chains.move_to_element(self.be.link(ui_name=self.menuchains[0],section=menu_section).loc).perform()
                    sub_section = self.be.icon(attr='sub',attr_partial=False,ui_name=self.menuchains[0],section=menu_section).xpath
                    self.be.wait(20).until(self.be.ec.visibility_of_element_located(sub_section))
                    break
                except:
                    time.sleep(10)
        self.be.link(ui_name=self.menuchains[-1], section=sub_section,ignore_hidden=True).click(1)
        self.be.waitForPageLoad()
        time.sleep(3)
