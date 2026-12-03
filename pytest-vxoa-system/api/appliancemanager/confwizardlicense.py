from api.appliancemanager.confwizard import InitConfWizard

class ConfWizardLicense(InitConfWizard):
    def __init__(self):
        super(ConfWizardLicense, self).__init__()
        self.el = self.be.el['vxoa_conf_wizard_license']
        self.el.update(self.be.el['vxoa_conf_wizard_common'])
        self.nextToCfgTab(self.el['text step5_desc'])
