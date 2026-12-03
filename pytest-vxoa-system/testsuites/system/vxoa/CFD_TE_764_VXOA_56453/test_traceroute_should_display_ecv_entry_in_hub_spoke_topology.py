import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_56453_cfd_temp import SystemVxoa56453CFDTemp

pytestmark = [
    pytest.mark.test_traceroute,
    pytest.mark.test_traceroute_should_display_ecv_entry_in_hub_spoke_topology
]
class TestTracerouteHubSpokeTopology(SystemVxoa56453CFDTemp, TestCase):
    """
    VXOA-61637: Test for checking traceroute from tga to tgb when ECVA is hub and ECVB is spoke. TE-780: VXOA-55563
    Features: CFD, ping, traceroute, VRF, Hub, Spoke, BIO
    author: Anil Rao
    """

    def test_traceroute_should_display_ecv_entry_in_hub_spoke_topology(self):
        self.hub_role = 1
        self.add_segments()
        self.set_label()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.removeBIO()
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])
        BIOdetail = {'name': "Catchall",
                     "topology": {
                         "topologyType": 2,
                         "hubs": [],
                         "useRegions": False,
                         "externalHubs": []
                     },
                     'wanPorts': {"primary": self.MPLS1, "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": [], "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])

        self.step.genStep("Get the hostname of ECVA which needs to be configured as hub")
        self.ecva_hostname = applianceGetBySp(RestURL.HOSTNAME, self.sp1)['hostname']
        self.step.genStep("Get the appliance data from gms REST")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genStep("Get the nepk id of ECVA")
        self.ne_id = [x for x in appliances if x['hostName'] == self.ecva_hostname][0]['nePk']
        hub_data = {
          "id": self.ne_id,
          "networkRole": self.hub_role,
          "site": "",
          "sitePriority": 0
        }
        self.step.genStep("Configure {} as hub".format(self.ecva_hostname))
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % str(self.ne_id), hub_data)
        time.sleep(60)
        self.step.genInfo("{} updated as hub".format(self.ecva_hostname))

        self.traceroute_flag= 0
        self.ping_flag = 0

        self.ping_flag = self.ping_status(self.src_sess1, self.flow_dst_ip1)
        self.traceroute_flag = self.traceroute_status(self.src_sess1, self.flow_dst_ip1, ip_to_be_verified=self.ecva_lan0)

        assert self.traceroute_flag and self.ping_flag, 'ping/traceroute not successful! traceroute_status:{}, ping_status:{}'.format(
            self.traceroute_flag, self.ping_flag)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.removeBIO()
            hub_data = {
              "id": self.ne_id,
              "networkRole": 0,
              "site": "",
              "sitePriority": 0
            }
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % str(self.ne_id), hub_data)
            time.sleep(60)
            self.step.genInfo("{} removed from hub".format(self.ecva_hostname))
            for src_sess in self.all_src_sess:
                src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)