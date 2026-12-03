from api.appliancemanager.confwizard import InitConfWizard

class ConfWizardHostname(InitConfWizard):
    def __init__(self):
        super(ConfWizardHostname, self).__init__()
        self.el = self.be.el['vxoa_conf_wizard_hostname']
        self.el.update(self.be.el['vxoa_conf_wizard_common'])
        self.nextToCfgTab(self.el['text step3_desc'])
        self.tb(index=self.el['table hdr_ipaddr'])
