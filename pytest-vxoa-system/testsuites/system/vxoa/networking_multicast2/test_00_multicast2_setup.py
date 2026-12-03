import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_00_multicast2_setup
]
class Test00Multicast2Setup(SystemVxoaVrfMulticast2Temp, TestCase):
    """
    Setup base config for phase2 multicast testcases.
    VXOA-62053 Setup for multicast phase2 (Multicast over SDWAN) testcases
    Test Steps:
    * Disable segmentation
    * Update deployment profile with required labels, fw modes, etc.
    * Create BIO and Apply it to appliances
    * Enable multicast on all appliances

    author: lab_user
    """

    def init(self):
        self.tCli = TunnelsCli()

    def test_00_multicast2_setup(self):
        self.step.genStep("Disable segmentation")
        self.disable_vrf()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        #self.set_label()
        # Update deployment profile
        for sp in self.sps:
            self.update_deployment_profile(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], zone_update=True, zones=self.zones,
                                               fwmode_update=True, fwmodes=self.fwmodes)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.enableSubnetSharing(sps=self.sps)
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        rest_data["overwriteExistingTunnels"] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, rest_data)
        time.sleep(10)
        
        self.step.genStep("Change Overlay Manager Settings tunnel to ipsec udp")
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i, info in enumerate(data["settings"]):
            data["settings"][info]["mode"] = "ipsec_udp"
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)
        self.step.genInfo("Overlay Manager Settings tunnel to ipsec udp: %s" % res)

        primary_intfs = ['wan0', 'wan1']
        sps0_intfs = self.interfaces[self.sps[0]['name']]
        wan0_idx = sps0_intfs.index('wan0')
        wan0_label = self.labels[self.sps[0]['name']][wan0_idx]
        wan1_idx = sps0_intfs.index('wan1')
        wan1_label = self.labels[self.sps[0]['name']][wan1_idx]
        pri_label_ids = self.get_label_ids(labels=[wan0_label])
        bkp_label_ids = self.get_label_ids(labels=[wan1_label])
        lbo_pri_label_ids = []
        lbo_bkp_label_ids = []
        BIOdetail = {'name': self.BIO1,
                     'wanPorts': {"primary": pri_label_ids, "backup": bkp_label_ids},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": lbo_pri_label_ids, "backup": lbo_bkp_label_ids}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=self.sps)
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=self.exp_tunnel_count, loops=30, interval=10, passthroughinclude=False)
        self.enable_multicast(sps=self.sps, enable=True)
        # Enable multicast debugs
        for spsession in self.spsessions:
            spsession.execute("logging local info")
            spsession.execute("logging feature pim info")
            spsession.execute("logging feature multicast info")

