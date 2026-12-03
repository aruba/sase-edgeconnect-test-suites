import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import random


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_48224
]
class Test_BGP_Bug_Fixed_48224(TestCase):
    """
    VXOA-48436: Summary routes are leaked to the LAN side BGP router;
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']

    def test_BGP_Bug_Fixed_48224(self):
        self.step.genStep(("The VXOA-48224 only fixed on trunk and " + lab_credentials.get('ip_0348') + "+ and " + lab_credentials.get('ip_0360') + "+"))
        sp_version = self.spsessions[0].execute("show version concise", timeout=60)
        curVer = re.findall(r'[0-9._]+', sp_version, re.M)[0]
        if curVer.startswith((lab_credentials.get('ip_0359'))):
            self.step.genStep(("The VXOA-48224 does not work on " + lab_credentials.get('ip_0359')))
        else:
            self.step.genStep("Add a static route by cli: subnet x.x.x.x/24")
            self.spsessions[0].execute(('subnet ' + lab_credentials.get('ip_0150') + '/24'))
            self.spsessions[0].execute('wr m')
            time.sleep(10)

            self.step.genStep("show subnet to check only SP advertisement flag is enable by default")
            applianceCliToShell(self.spsessions[0])
            exp_ss_ret = self.spsessions[0].execute(("sc sh subnet | grep '" + lab_credentials.get('ip_0150') + "/24'"))
            applianceShellToCli(self.spsessions[0])
            assert_true('ADV' in exp_ss_ret and 'ADV_BGP' not in exp_ss_ret and 'ADV_OSPF' not in exp_ss_ret)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Remove the static route x.x.x.x/24")
            self.spsessions[0].execute(('no subnet ' + lab_credentials.get('ip_0150') + '/24'))

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)