from api.appliancemanager.confwizard import InitConfWizard

class ConfWizardFinish(InitConfWizard):
    def __init__(self):
        super(ConfWizardFinish, self).__init__()
        self.el = self.be.el['vxoa_conf_wizard_finish']
        self.el.update(self.be.el['vxoa_conf_wizard_common'])
        self.el.pop('link def_apply_next')
        self.nextToCfgTab(self.el['text step9_desc'])
        
