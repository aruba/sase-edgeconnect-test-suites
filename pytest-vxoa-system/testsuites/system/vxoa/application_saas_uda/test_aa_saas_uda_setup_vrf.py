import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_saas_uda_temp import *


pytestmark = [
    pytest.mark.systemtest_saas_user_define_application_vrf,
    pytest.mark.test_aa_saas_user_define_appliacation_setup_vrf
]
class TestSaasUserDefineAppliacationSetup(SystemVxoaSaasUdaTemp, TestCase):
    """
    Setup for saas user define appliacation
    author: mchavda
    """
    def init(self):
        self.intf = [self.dep_interfaces]

    def test_aa_saas_user_define_appliacation_setup_vrf(self):
        self.tunnel_setting_ipsec_udp()
        self.enable_vrf()
        time.sleep(180)
        # self.update_deployment_profile(sp=self.sp1, all_update=False, label_update=True, fwmode_update=True) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        # self.update_deployment_profile(sp=self.sp2, all_update=False, label_update=True, fwmode_update=True) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp1)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.addSubnet()
        self.configureBoostLicenseUnderDeployment()
        BIOdetail = {'name': self.BIO2,
                     'wanPorts': {"primary": [self.MPLS1], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_saas_traffic\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO2, sps=[self.sp1, self.sp2])
        self.verifyTunnelsUpCount(self.sp1, 1)
        self.verifyTunnelsUpCount(self.sp2, 1)
        self.add_nameserver_tg(tg=self.traffic_src1, nameserver=self.flow_dst_ip1)

        self.interfaceConfig(self.sp1, interface=self.dep_interfaces[1], state=False)
        self.setUpOptimizingSaaSServices()
        self.decryptUseCaCertificate()
        self.addUserdefinedSaasApplication()
        self.verifyUDAonGMs()
        self.synchronizeApplianceConfiguration()
        self.verifyAppSync(self.sp1)
        self.verifyAppSync(self.sp2)

        self.changeSaasOptimizeAdvertiseOnAppliance(client_enabled=True, advertise_value=False, rtt_threshold=100)
        self.verifyAppMonitor(self.sp1)
        self.verifyAppMonitor(self.sp2)

        for domain in [self.domain_ping, self.domain_4_ping, self.domain_5_ping, self.domain_8_ping, self.domain_11_ping]:
            self.sendCurlTraffic(domain=domain, multiTry=True)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            time.sleep(300)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
