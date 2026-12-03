from api.appliancemanager.confwizard import InitConfWizard

class ConfWizardWel(InitConfWizard):
    def __init__(self):
        super(ConfWizardWel, self).__init__()
        self.el = self.be.el['vxoa_conf_wizard_welcome']
        self.el.update(self.be.el['vxoa_conf_wizard_common'])
        self.el.pop('link def_apply_next')
        
