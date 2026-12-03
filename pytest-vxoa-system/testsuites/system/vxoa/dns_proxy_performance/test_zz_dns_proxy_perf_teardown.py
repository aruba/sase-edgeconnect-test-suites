import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_zz_dns_proxy_perf_teardown
]
class TestZzDnsProxyPerformanceTeardown(SystemVxoaVRFTemp, TestCase, FlowsHelpers):
    """
    Steps:
        1. Delete DNS proxy configuration from all appliances
        2. Remove loopback interfaces
        3. Remove static routes from TG servers
        4. Clean up overlays and segments
        5. Reset appliance configurations to default state

    Jira Id :-- VXOA-81172
    author: vikas
    Category/group:DNS Proxy
    Feature:DNS Proxy
    CFD: TE-1432
    Supported version: <redacted-ip>
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tg_used = self.drive_data['tgs']
        self.tg_sessions = createSpecificTgInfos(self.tg_used, 'full')
        self.query_file_name = self.drive_data['query_file'][0]
        self.catchall = self.drive_data['overlays'][0]
        self.loopbackint = self.drive_data['loopbacks'][0]
        loopbackipmask = self.drive_data['loopbacks'][1]
        self.loopbackip = loopbackipmask.split("/")[0]
        self.loopbackmask = loopbackipmask.split("/")[1]
        self.segment_name = self.drive_data['segments']

    def test_zz_dns_proxy_perf_teardown(self):
        self.step.genStep("Remove the Dns Proxy configuration on ECVC")
        self.remove_dns_proxy(sps=self.sps[2])

        self.step.genStep("Remove the loopback interface")
        self.remove_loopback(sps=self.sps[2])

        self.step.genStep("Remove the segments from the appliances")
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True, interfaces=['lan2'],
                                           vrfs=['Default'],zones=['Default'],labels=['NoLabel'],
                                           fwmodes=['AllowAll'])
        self.update_deployment_profile_vrf(sp=self.sps[2], only_vrf_update=True, interfaces=['lan1'],
                                           vrfs=['Default'],zones=['Default'],labels=['NoLabel'],
                                           fwmodes=['AllowAll'])

        self.step.genStep("Remove all the segments from the appliances")
        self.delete_segments()
        self.disable_vrf()
        self.step.genStep("Remove the overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.step.genStep("Remove the static route on server TGa2 pointing to loopback ip via eth1")
        self.tg_sessions[1]['tgsess'].execute(f"ip route del {self.loopbackip}/{self.loopbackmask} via "
                                              f"{self.tb_params['ecva-lan2-ip']} dev eth1")
        self.tg_sessions[1]['tgsess'].execute(f"ip route del {self.drive_data['loopbacks'][3]}/{self.loopbackmask} via "
                                              f"{self.tb_params['ecva-lan2-ip']} dev eth1")

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
        list(map(lambda x: x['tgsess'].close(), self.tg_sessions))

    def remove_loopback(self, sps):
        """
        Remove the loopback interface on the specified appliance.
        """
        data={}
        appliancePostBySp(RestURL.LOOPBACK, data, sps)

    def remove_dns_proxy(self, sps):
        """
        Remove the Dns Proxy configuration on the specified appliance.
        """
        data={}
        appliancePostBySp(tail_url=RestURL.DNS_PROXY, sp=sps, data=data)

    def delete_segments(self):
        segments = self.get_segments(detail=False)
        for seg in segments:
            if seg !='0':
                tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + seg
                deleteGmsRestSession(tail_url)

        self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
        time.sleep(90)  # waiting for vrf setting to get push to all appliances from orchestrator
        self.step.genInfo("Existing VRF segments deleted")