from api.appliancemanager.appliancemgmt import ApplianceMgmt
import logging
class AdminDns(ApplianceMgmt):
    def __init__(self):
        super(AdminDns, self).__init__(["Administration", "DNS"])
        self.el = self.be.el['vxoa_admin_dns']
        self.tb(index=self.el['table domain_name'])
        
    def clear_settings(self):
        for el in list(self.be.dict_filter(self.el,'inputbox ns_').values()):
            self.be.inputbox(ui_name=el,axes='following-sibling').set('')
        self.tb.delete()
        apply_button = self.be.button(ui_name=self.el['button apply'],section=self.be.icon(attr=self.el['icon apply_container']).loc)
        if apply_button.is_enabled():
            apply_button.click(1)
            self.be.wait(10).until(self.be.ec.invisibility_of_element_located(self.be.icon(attr=self.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
