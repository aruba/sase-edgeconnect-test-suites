from api.appliancemanager.confwizard import InitConfWizard

class ConfWizardDateTime(InitConfWizard):
    def __init__(self):
        super(ConfWizardDateTime, self).__init__()
        self.el = self.be.el['vxoa_conf_wizard_datetime']
        self.el.update(self.be.el['vxoa_conf_wizard_common'])
        self.tb(index=self.el['table server_ip'])
        self.nextToCfgTab(self.el['text step4_desc'])
    
    def parseRest(self, rest):
        timezone = rest['timeTmp']['zone'].replace('_', ' ')
        timezone = 'UTC' if timezone == 'Etc/UTC' else timezone
        server = []
        if 'server' in rest['ntp']:
            for entry in list(rest['ntp']['server']['address'].values()):
                server.append([entry['self'], str(entry['version'])])
        return {'timezone':timezone, 'ntp':rest['ntp']['enable'], 'server':server}
