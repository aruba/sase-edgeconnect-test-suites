from api.appliancemanager.confwizard import InitConfWizard

class ConfWizardChangePsw(InitConfWizard):
    def __init__(self):
        super(ConfWizardChangePsw, self).__init__()
        self.el = self.be.el['vxoa_conf_wizard_change_password']
        self.el.update(self.be.el['vxoa_conf_wizard_common'])
        self.nextToCfgTab(self.el['text step6_desc'])
        self.tb.table = self.be.icon(attr=self.el['icon usr_section']).xpath
