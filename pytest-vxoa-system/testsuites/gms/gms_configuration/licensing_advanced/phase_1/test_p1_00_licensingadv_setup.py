import pytest
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p1_00_licensingadv_setup
]
class TestP100LicensingAdvSetup(unittest.TestCase):
    """
    Setup environment for Licensing UI advanced
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        
    def test_P100LicensingAdvSetup(self):
        self.step.genStep('Remove overlays in Orch')
        gmsrest = GmsRest()
        gmsrest.delOverlays()
        self.step.genStep('Remove appliances in Orch')
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            deleteGmsRestSession(GmsRestURL.APPLIANCE_NEPK % app['nePk'])
        self.step.genStep('Remove EC license in Portal')
        portal = PortalRest()
        portal.modifyAccount(self.drive_data['account'][0], {'licenses':{'fx':{'enable':False}}})
        self.step.genStep('Disapprove all appliances in Portal')
        portal.disapproveAll(self.drive_data['account'][0])
        self.step.genStep('Remove appliance account info')
        appliancePostByIndex(RestURL.SPPORTAL_REGISTER, {"account":"","accountKey":"","group":"","site":""}, 'A')
        appliancePostByIndex(RestURL.SPPORTAL_REGISTER, {"account":"","accountKey":"","group":"","site":""}, 'B')
        self.step.genStep('Remove .ecaccount .token .usewizard serial.conf in appliances')
        sess = [ApplianceSession(ApMgmGlobals.getApplianceByIndex('A')),ApplianceSession(ApMgmGlobals.getApplianceByIndex('B'))]
        for ses in sess:
            applianceCliToShell(ses)
            ses.execute('cd /var/opt/tms')
            ses.execute('rm -f .ecaccount .token .usewizard serial.conf')
            applianceShellToCli(ses)
            ses.execute('write memory')
        self.step.genStep('Reboot appliances')
        for ses in sess:
            ses.execute('reboot')
        session.waitForAppliancesToReboot(sess)
        self.step.genStep('Get portal license usage')
        usage = portal.getLicenseUsage(self.drive_data['account'][0])
        self.step.genInfo('License Usage: %s' % usage)
        
    def tearDown(self):
        self.step.genStep('Waiting 120s')
        time.sleep(120)
