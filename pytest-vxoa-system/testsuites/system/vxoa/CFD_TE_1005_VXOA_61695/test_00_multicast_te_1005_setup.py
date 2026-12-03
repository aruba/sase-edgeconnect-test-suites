import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.test_multicast_te_1005,
    pytest.mark.test_00_multicast_te_1005_setup
]
class Test00MulticastTe1005Setup(SystemVxoaMulticastTe1005Temp, TestCase):
    """
    VXOA-61736: Testcase to setup base config for multicast group filtering testcases
    Setup base config for multicast group filtering testcases.
    1. Configure tunnel settings, Create BIO
    2. Apply BIO and verify the tunnels
    3. Enable multicast
    Features covered: Multicast group filtering, PIM, IGMP, Multicast, Address group
    author: bharath.g-m
    """

    def init(self):
        self.tCli = TunnelsCli()
        self.loopbackint = self.drive_data['loopbacks'][0]
        loopbackipmask = self.drive_data['loopbacks'][1]
        self.loopbackip = loopbackipmask.split("/")[0]
        self.loopbackmask = loopbackipmask.split("/")[1]
        self.loopbackzone = self.drive_data['loopbacks'][2]

    def test_00_multicast_te_1005_setup(self):
        self.step.genStep("Disable segmentation")
        self.disable_vrf()
        # Update deployment profile
        for sp in self.sps:
            # This is called to set labels, vrfs, fwmodes and zones on interfaces
            self.update_deployment_profile(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], zone_update=True, zones=self.zones,
                                               fwmode_update=True, fwmodes=self.fwmodes)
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

        BIOdetail = {'name': self.BIO1,
                     'wanPorts': {"primary": ['1', '2', '7', '6'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.overlay}}
        self.step.genStep("Creating overlays")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.ol_id = self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")
        self.step.genStep('Apply the overlay.')
        self.applyBIO(BIO=self.BIO1, sps=self.sps)
        self.step.genStep('Sleep 60 seconds.')
        time.sleep(60)

        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=self.exp_tunnel_count, loops=30, interval=10,
                                       passthroughinclude=False)

        self.add_loopback(sps=[self.sps[1]], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackmask)
        self.enable_multicast(sps=self.sps, enable=True)
        self.step.genStep("Config multicast loopbackip (%s) as rp on %s, %s and %s" % (self.loopbackip,
                                                                                         self.sps[0]['name'],
                                                                                         self.sps[1]['name'],
                                                                                         self.sps[2]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.loopbackip, intf_list=["lan2", "wan0"])
        self.config_multicast(sp=self.sps[1], rp=self.loopbackip, intf_list=["lan0", "wan0"])
        self.config_multicast(sp=self.sps[2], rp=self.loopbackip, intf_list=["lan0", "wan0"])
        # Enable multicast debugs
        for spsession in self.spsessions:
            spsession.execute("logging local info")
            spsession.execute("logging feature pim info")
            spsession.execute("logging feature multicast info")
        #Configure one of the router to be the Multicast DR in one branch
        self.spsessions[2].execute("pim interface lan0 dr-priority 50")
        # Add route on TG
        self.tgs[1]['tgsess'].execute("ip route add %s/32 via %s" %(self.mcast_group, self.tb_params['ecve-lan0-ip']))
        output = self.spsessions[1].execute("show tunnel %s" % "to_" + self.sps[2]['name'] + "_" + self.BIO1)
        match = re.findall('Tunnel to_%s_%s\((.*)\) state' % (self.sps[2]['name'], self.BIO1), output)
        self.bonded_tunnel = match[0]
        # Configure route policy on RP
        self.step.genStep("Configure route policy")
        self.create_route_policies(sps=self.sps[1], priority=10, acl='', src_ip= self.loopbackip +"/"+ self.loopbackmask,
                                   dst_ip = self.tb_params['ecve-lan0-ip']+"/24",
                                   auto_ena=False, auto_mod='default', drop_ena=False, tun_pri=self.bonded_tunnel)
        # Disable Enforce Overlay on RP
        json_data = applianceGetBySp(RestURL.SYSTEM, self.sps[1])
        json_data['enforce_overlay']= False
        appliancePostBySp(RestURL.SYSTEM, json_data, self.sps[1])

