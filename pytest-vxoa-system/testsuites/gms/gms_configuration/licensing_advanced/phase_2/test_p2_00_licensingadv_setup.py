import pytest
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p2_00_licensingadv_setup
]
class TestP200LicensingAdvSetup(unittest.TestCase):
    """
    Setup environment for Licensing UI advanced
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        
    def test_P200LicensingAdvSetup(self):
        self.step.genStep('Configure EC license in Portal')
        exp_dt = int(time.time()/60/60/24+30)*60*60*24*1000
        portal = PortalRest()
        portal.modifyAccount(self.drive_data['account'][0], {'licenses':{'fx':{'enable':True,'base':1,'expire':exp_dt}}})
        self.step.genStep('Input appliance account info')
        account_info = {"account":self.drive_data['account'][0],"accountKey":self.drive_data['key'][0],"group":"","site":""}
        appliancePostByIndex(RestURL.SPPORTAL_REGISTER, account_info, 'A')
        appliancePostByIndex(RestURL.SPPORTAL_REGISTER, account_info, 'B')
        time.sleep(120)
        self.step.genStep('Approve appliances from Orch')
        discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
        group_id = [x for x in getGmsRestSession(GmsRestURL.GMS_GROUP) if x['subType'] == 3][0]['id']
        for app in discovered:
            postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % app['id'], {'id': group_id})
        self.step.genStep('Grant and change EC Licenses from Orch')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for ap in appliances:
            postGmsRestSession(GmsRestURL.LICENSE_PORTAL_APPLIANCE_GRANT_NEPK % ap['id'], {})
            postGmsRestSession(GmsRestURL.LICENSE_PORTAL_EC_NEPK % ap['id'], {"license":{"plus":{"enable":False},"boost":{"enable":False,"bandwidth":0}}})
        self.step.genStep('Get portal license usage')
        usage = portal.getLicenseUsage(self.drive_data['account'][0])
        self.step.genInfo('License Usage: %s' % usage)
        
    def tearDown(self):
        self.step.genStep('Waiting 60s')
        time.sleep(60)
