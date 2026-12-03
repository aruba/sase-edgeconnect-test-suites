from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

class SystemVxoaOverlaysLinkBondingPolicy(FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Add a new overlay with a specific link bonding policy and apply it to appliances.
    2. Verify 1 overlay and 2 underlay tunnels are created and up - active.
    3. Send matched traffic from tga to tgb.
    4. Verify traffic is load-balanced through 2 underlay tunnels.
    5. Configure loss to a proper value for eth1, eth2 on wanem.
    6. Wait for 90 secs.
    7. Verify traffic is using the best quality underlay tunnel for "High Availability", "High Quality", still load-balance for "High Throughput", "High Efficiency".
    8. Restore loss to 0 on wanem.
    9. Verify traffic is load-balanced again.
    author: yizhang
    """
    def init(self):
        self.bonding_policy = None
        self.loss = None
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.tgs = createAllTgInfos()
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.max_bw = applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW']
        hostname = self.sps[1]['name'].upper()
        self.primary1_udl_tunnel = "to_%s_%s-%s" % (hostname, self.drive_data['wan_labels'][0], self.drive_data['wan_labels'][0])
        self.primary2_udl_tunnel = "to_%s_%s-%s" % (hostname, self.drive_data['wan_labels'][1], self.drive_data['wan_labels'][1])
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.init()
    
    def __getTunnelTraffic(self, tunnel):
        result = self.spsessions[0].execute("show tunnel %s" % tunnel)
        traffic = int(re.findall(r'LAN Rx Bytes.*?(\d+)', result)[0])
        return traffic
    
    def __verifyTunnelTraffic(self, phase):
        output1= self.spsessions[0].execute("show tunnel %s" % self.primary1_udl_tunnel)
        str= ' '.join(output1.split())
        tunnel_1= re.findall(r'\((t.+)\)',str)[0]
        output2=self.spsessions[0].execute("show tunnel %s" % self.primary2_udl_tunnel)
        str2= ' '.join(output2.split())
        tunnel_2= re.findall(r'\((t.+)\)', str2)[0]

        tc_status = {'1': self.primary2_udl_tunnel}
        self.step.genStep("Phase #%s verification." % phase)
        self.step.genInfo("Get original traffic of underlay tunnels.")
        data={'type':'tunnel','name':tunnel_2,'filter':'0'}
        k1=  appliancePost('stats/realtimeStats', {"type": "tunnel", "name": tunnel_1, "filter": "0"})
        k2 = appliancePost('stats/realtimeStats', {"type": "tunnel", "name": tunnel_2, "filter": "0"})
        k1_index= k1['WTX_BYTES'][0][1]+k1['OHEAD_WTX_BYTES'][0][1]
        k2_index= k2['WTX_BYTES'][0][1]+k2['OHEAD_WTX_BYTES'][0][1]
        self.step.genInfo("Sleep 240 seconds for sending traffic.")
        time.sleep(240)
        self.step.genInfo("Get final traffic of underlay tunnels.")
        #fin_pri1_traffic = self.__getTunnelTraffic(self.primary1_udl_tunnel)
        k1 = appliancePost('stats/realtimeStats', {"type": "tunnel", "name": tunnel_1, "filter": "0"})
        k2 = appliancePost('stats/realtimeStats', {"type": "tunnel", "name": tunnel_2, "filter": "0"})
        k1_index = k1['WTX_BYTES'][0][1]+k1['OHEAD_WTX_BYTES'][0][1]
        k2_index = k2['WTX_BYTES'][0][1]+k2['OHEAD_WTX_BYTES'][0][1]
        #1KByte/s = 8Kbps
        #For bandwidth:1 MBit/s = 1 Mbps = 1,000 Kbps = 1000 Kbit/s
        #pri1_bw = (float(fin_pri1_traffic - orig_pri1_traffic)/60/1000) * 8
        pri1_bw=k1_index*8/1000
        pri2_bw=k2_index*8/1000
        self.step.genInfo("Bandwidth for primary underlay tunnel: %s Kbps." % pri1_bw)
        self.step.genInfo("Bandwidth for backup underlay tunnel: %s Kbps." % pri2_bw)
        self.assertion(phase, pri1_bw, pri2_bw)
    
    def assertion(self, phase, bw1, bw2):
        pass
    
    def systemVxoaOverlaysLinkBondingPolicy(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        list(map(lambda x: x.execute("system network-memory erase"), self.spsessions))
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        self.step.genStep("Enable option 'Automatically include local subnets'.")
        list(map(lambda x: x.execute("system auto-subnet add-local enable"), self.spsessions))
        list(map(lambda x: x.execute("system auto-subnet add-local-lan enable"), self.spsessions))
        list(map(lambda x: x.execute("system auto-subnet add-local-wan enable"), self.spsessions))

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        """
        Latest response from Lokesh:
        So when we add browout loss threshold, our FEC engine has the capability to correct some loss and that's the reason why
        You don't see it go to backup because we are able to correct some loss and be below the given threshold limit.

        If you need to automate this use case then increase the threshold to a higher value.

        PS - For High availability mode where we do 1:1 fec, we can correct a very high loss (approx 30%), for rest of the modes the
        Correction value is not that high.

        Thanks,
        -Lokesh
        """
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (ol, bonding_policy_map[str(self.bonding_policy)]))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]], wan_labels[self.drive_data['wan_labels'][1]]],"backup": []}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

        # Set max bandwidth to be 4000
        self.setTunnelBandwidth()
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        # Set shaper outbound wan max bandwidth to be 100%, otherwise the flow data rate will be affected.
        self.step.genStep("Set shaper outbound wan traffic-class 1 max bandwidth to be 100.")
        list(map(lambda x: x.execute("shaper outbound wan traffic-class 1 max-bandwidth 100"), self.spsessions))
        list(map(lambda x: x.execute("write memory"), self.spsessions))
        time.sleep(15)
        self.step.genStep("Killall iperf to abort the traffics generated by iperf.")
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        self.step.genStep("Send matched traffic from tga to tgb.")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.port, protocol='udp')

        self.step.genStep("Sleep 30 seconds for flow to go into stable.")
        time.sleep(30)

        self.step.genStep("Verify flow count should be 1.")
        assert_true(self.verifyFlowsCount(expected=1, ports=self.port))

        rmWanemDelay(self.wanemsession)
        self.step.genStep("Wait for 90s.")
        time.sleep(90)
        
        self.__verifyTunnelTraffic(phase=1)
        
        self.step.genStep("Configure loss to %s for eth1 on wanem." % self.loss)
        cfgWanDelayLoss(self.wanemsession, "4000 4000 0 %s" % self.loss, "4000 4000 0 %s" % self.loss)
        self.step.genStep("Sleep 120 seconds for config loss %s to take into effect." % self.loss)
        time.sleep(120)
        
        self.__verifyTunnelTraffic(phase=2)

        rmWanemDelay(self.wanemsession)
        self.step.genStep("Wait for 2 mins.")
        time.sleep(120)
        
        self.__verifyTunnelTraffic(phase=3)

    def setTunnelBandwidth(self):
        for ap in ["yes", "no"]:
            json_data = applianceGet(RestURL.DEPLOYMENT, other_app=ap)
            self.step.genInfo(json_data)
            #Set wan0 and wan1 outbound to max bandwidth according to different appliance mode: router/bridge/server
            mod = json_data["sysConfig"]["mode"]
            for i,modeIfs in enumerate(json_data["modeIfs"]):
                ifName = modeIfs["ifName"].encode('raw_unicode_escape')
                if ifName=='wan0' or ifName=='wan1' or ifName=='bvi0' or ifName=='bvi1' or ifName=='mgmt0':
                    # bridge mode
                    if mod == 'bridge' and ifName == 'bvi0':
                        json_data["modeIfs"][i]["applianceIPs"][0]["brifs"]['wan0']["maxBW"]["outbound"] = self.max_bw
                    elif mod == 'bridge' and ifName == 'bvi1':
                        json_data["modeIfs"][i]["applianceIPs"][0]["brifs"]['wan1']["maxBW"]["outbound"] = self.max_bw
                    # inline router mode or server mode
                    else:
                        json_data["modeIfs"][i]["applianceIPs"][0]["maxBW"]["outbound"] = self.max_bw

            ret = appliancePost(RestURL.DEPLOYMENT, json_data, other_app=ap)

    def tearDown(self):
        try:
            rmWanemDelay(self.wanemsession)
            closeWanemCliSession(self.wanemsession)
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)