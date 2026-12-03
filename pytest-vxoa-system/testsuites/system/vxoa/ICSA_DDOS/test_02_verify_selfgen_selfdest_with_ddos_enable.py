import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_02_verify_selfgen_selfdest_ddos_enable
]
class Test_02_Verify_SelfGen_SelfDest_Ddos_Enable(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_02_Verify_SelfGen_SelfDest_DdosEnable
    author: Srajappa
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Basic Funtionality test of Self-Gen and Self-Dest traffic (ICMP, TCP, UDP) before and after enabling DDOS
    Steps:
    1. Disable DDOS on ECVA and ECVB
    2. Send Self gen and self dest ICMP traffic and verify the flows
    3. Repeat step 2 for TCP and UDP
    4. Repeat step 2 and 3 with DDOS enabled, verify that the flows are DDOS monitored and not dropped
    Testcases Covered:
    1. Verify self destined traffic works with DDOS disabled.
    2. Verify self gen traffic works with DDOS disabled.
    3. Verify self destined traffic works with DDOS enabled.
    4. Verify self gen traffic works with DDOS enabled.
    """
    def init(self):
        self.nepks = self.getAllApplianceID()
        pass

    def test_02_verify_selfgen_selfdest_ddos_enable(self):
        self.step.genStep("Disable ddos in ecva and ecvb")
        status=self.disable_ddos(self.spsessions)
        assert_true(status)
        self.step.genStep("Verify Selfgen traffic with ping to <wanem_IP> from ECVA wan0")
        logger.info(self.testbed_params["WANEM_DPIP1"])
        self.sendallTraffic(src=self.sps[0], dst=self.wanem_info[0]['name'], src_ip=self.testbed_params['SP1_APPIP'], ping=False, ping_sp=True,
                            src_type='sp', dst_type='wanem', wanem_ip=self.testbed_params["WANEM_DPIP1"],dst_ip=self.testbed_params["WANEM_DPIP1"])
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.testbed_params['SP1_APPIP'],dst=self.testbed_params["WANEM_DPIP1"],protocol="icmp")
        assert_true(flow)
        self.abortSpTraffic(src=self.sps[0], only_source=True)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")

        self.step.genStep("Verify Self destined traffic with ping to ecva lan0 from tg ip")
        self.sendallTraffic(src=self.tg_ses[0].session['name'], src_ip=self.testbed_params["TG1_DPIP"], dst_type='',dst_ip=self.testbed_params['ecva-lan0-ip'])
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.testbed_params["TG1_DPIP"],dst=self.testbed_params['ecva-lan0-ip'],protocol="icmp")
        assert_true(flow)
        self.abortSpTraffic(src=self.sps[0], only_source=True)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")

        self.step.genStep("Enable ddos in ecva and ecvb")
        status=self.enable_ddos(self.spsessions)
        assert_true(status)
        self.step.genStep("Verify Selfgen traffic with ping to <wanem_IP> from ECVA wan0")
        logger.info(self.testbed_params["WANEM_DPIP1"])
        self.sendallTraffic(src=self.sps[0], dst=self.wanem_info[0]['name'], src_ip=self.testbed_params['SP1_APPIP'], ping=False, ping_sp=True,
                            src_type='sp', dst_type='wanem', wanem_ip=self.testbed_params["WANEM_DPIP1"],dst_ip=self.testbed_params["WANEM_DPIP1"])
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.testbed_params['SP1_APPIP'],dst=self.testbed_params["WANEM_DPIP1"],protocol="icmp")
        assert_true(flow)
        self.abortSpTraffic(src=self.sps[0], only_source=True)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")

        self.step.genStep("Verify Self destined traffic with ping to ecva lan0 from tg ip")
        self.sendallTraffic(src=self.tg_ses[0].session['name'], src_ip=self.testbed_params["TG1_DPIP"],dst_type='',dst_ip=self.testbed_params['ecva-lan0-ip'])
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.testbed_params["TG1_DPIP"],dst=self.testbed_params['ecva-lan0-ip'],protocol="icmp")
        assert_true(flow)
        self.abortSpTraffic(src=self.sps[0], only_source=True)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")


    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genStep("Abort traffic in tg's")
        for tg in self.tg_ses:
            self.ping_iperf_abort(src_tg=tg)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
