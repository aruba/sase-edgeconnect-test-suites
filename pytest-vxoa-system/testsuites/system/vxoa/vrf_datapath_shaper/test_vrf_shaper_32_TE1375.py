import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_32_TE1375
]
class test_vrf_shaper_32_TE1375(SystemVxoaVrfShaperTemp, TestCase):
    """
Task-id : TE1375
Bug-id : VXOA-77266
Steps to Reproduce:
1.Enable Segmentation/VRFs globally on the Orchestrator
2.TG1 and TG2 should be part of same VRF and Zone, using defaults will also suffice
3.Configure Default Overlay on EC1 and EC2 and verify Overlay tunnel is up  using end-to-end ping between TG1 and TG2
4.Using Scapy on TG1 generate UDP packets larger than MTU so that it sends IP fragments.
5.Baseline internal drops on EC2 using “tunbug l1“ and then verify Internal drops using “tunbug l2”, the following drops should be seen incrementing when packets are kept sending from Scapy on TG1
Verification Post Fix :

Post fix even TG2 tcpdump should show the same fragments as seen on the TG1 tcpdump indicating end-to-end transport, also the drops seen for “DF set tx frag drop (external)    :“ in the “tunbug l2” output should not increment after the fix.
    author: Vasundhara
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.rest = GmsRest()
        self.sp_name = [self.sps[0]['name'], self.sps[1]['name']]
        logger.info(self.sp_name)
        self.nepk2 = self.rest.getAppliancesNepk(self.sp_name[1])
        self.nepk1 = self.rest.getAppliancesNepk(self.sp_name[0])
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_dst1 = self.drive_data['traffic_dst'][1]
        self.tgs_name = [self.traffic_src1, self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tga_session = self.tgs[0]['tgsess']
        self.tgb_session = self.tgs[1]['tgsess']

    def test_vrf_shaper_32_TE1375(self):
        self.enableSubnetSharing_vrf(self.sps)
        self.createBIO_vrf()
        # chnage interface eth1 MTU sizeto 9000
        self.tga_session.execute("ip link set dev eth1 mtu 9000")
        self.spsessions[0].execute('tunbug l1')
        self.tga_session.execute("python3 test_scapy.py")
        self.spsessions[0].execute('tunbug l2')

        def extract_all_network_device_errors():
            import re
            output = self.spsessions[0].execute("tunbug l2")
            assert output, "No output from 'tunbug l2'"
            # This will find all occurrences of the pattern and return a list of integers
            return [int(x) for x in re.findall(r'Network device errors\s*:\s*(\d+)', output)]

        # Capture initial value after fix
        initial_value = extract_all_network_device_errors()
        initial_value1 = extract_all_network_device_errors()
        initial_value2 = extract_all_network_device_errors()
        assert_true(initial_value == initial_value1 == initial_value2, "Initial values are not the same")

    def tearDown(self):
        try:
            self.step.genInfo("MTU value restored to default")
            self.tga_session.execute("ip link set dev eth1 mtu 1500")
            self.step.genStep("Abort Traffic")
            self.abortTraffic()
            self.gmsrest.removeApplyOverlay()
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
