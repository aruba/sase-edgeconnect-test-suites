from api.appliancemanager.appliancemgmt import ApplianceMgmt
import logging,time
from api.common.globals import ApMgmGlobals

logger=logging.getLogger(__name__)

class InitConfWizard(ApplianceMgmt):
    def __init__(self):
        super(InitConfWizard, self).__init__(["Configuration", "Initial Config Wizard"], False)
        time.sleep(10)
        self.el = self.be.el['vxoa_conf_wizard']
        self.tb = self.tb(table=self.el['text def_mac_assign'], index=self.el['table name'])
        self.test_app = ApMgmGlobals.APPLIANCE['name'][-1]

