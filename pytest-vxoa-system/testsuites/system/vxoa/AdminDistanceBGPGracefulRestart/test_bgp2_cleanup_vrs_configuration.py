import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.Test_BGP2_Cleanup_VRs_Config
]
class Test_BGP2_Cleanup_VRs_Config(TestCase):
    """
    Clean up BGP2 VRs Loopback and BGP OSPF configuration to avoid VXOA-51666 happen after upgrade.
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genStep("Login SQA BGP Regression2 VRs")
        self.vrs = createAllVRInfo()
        # self.step.genInfo(self.vrs)

    def test_BGP2_Cleanup_VRs_Config(self):
        self.step.genStep('Clean up BGP2 VRs Loopback and BGP OSPF configuration to avoid VXOA-51666 happen after upgrade.')
        for vr in self.vrs:
            self.step.genStep('Clean up %s' % vr['name'])
            vr['vr_sess'].execute("enable", timeout=90)
            vr['vr_sess'].execute("terminal length 0", timeout=90)

            self.step.genStep('Remove BGP and OSPF')
            removeVRBGPOSPF(vr['vr_sess'], 'both')

            self.step.genStep('Remove Loopback Interfaces')
            vr_loopback = []
            vr_out = vr['vr_sess'].execute("sh run | include interface Loopback", timeout=90)
            if vr_out:
                rows = vr_out.splitlines()
                for lo in rows:
                    if str(lo).strip().startswith('interface Loopback'):
                        vr_loopback.append(str(lo).strip())
                logging.info('VR Loopback: %s' % vr_loopback)
            if len(vr_loopback) >= 1:
                vr['vr_sess'].execute("conf t")
                for lo in vr_loopback:
                    vr['vr_sess'].execute("no %s" % lo)
                vr['vr_sess'].execute("end")
                vr['vr_sess'].execute("write")
                time.sleep(10)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
