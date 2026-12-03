import time

from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *


class SystemVxoaIPHeaderCompressionTemp(FlowsHelpers, TestCase):
    """
    Steps of this template:
    1.Configure and apply BIO
    2.Verify the tunnels are up
    3.If using route policy instead of BIO, Use Application as match criteria to add route policy
    4.Set the route policy destination on local appliance and remote appliance
    5.Configure IP Header Compression in Optimization Policy
    5.Send openssl command to the internet
    6.Check the flow details

    author: rbaranwal
    """

    # Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnelName = []
        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.tgb_eth1_ip = self.tb_para['TG2_DPIP']

        # Opt
        self.opt_policy_header_compression = 'Yes'
        self.global_header_compression_flag = "true"
        self.exp_header_compression_val_in_flow = "Yes"
        self.gmsrest = GmsRest()
        self.boostEnable = True
        self.boostBW = int(self.drive_data['boost_bandwidth'][0])
        self.server_name = self.drive_data['server'][0]
        self.app_def = self.drive_data['application_definition'][0]
        self.port = self.drive_data['server'][1]
        self.BIOName = self.drive_data['BIO'][0]
        self.init()

    def systemIPHeaderCompressionTemp(self):
        self.__addLanRoutes()
        self.__enableLocalSubnets()
        self.configure_global_ipheader_compression_flag(self.spsessions[1])
        self.verify_global_ipheader_compression_flag(self.spsessions[1])
        self.configureBIO()
        self.configOptPolicy()
        assert_true(self.verifyFlowsDetails(priority='10', other_app='no'))

    def systemIPHeaderCompressionRoutePolicyTemp(self):
        self.tunnelName = self.createIPSecTunnels()
        assert_true(self.verifyTunnelUp(self.tunnelName[0]))
        self.__addLanRoutes()
        self.__enableLocalSubnets()
        self.configure_global_ipheader_compression_flag(self.spsessions[1])
        self.verify_global_ipheader_compression_flag(self.spsessions[1])
        if self.boostEnable:
            self.configure_boost(self.boostBW)
        else:
            self.configure_boost(0)
        self.configRoutePolicy()
        self.configOptPolicy()
        assert_true(self.verifyFlowsDetails(priority='10', other_app='no'))

    # Create IPSec Tunnel between SP1 and SP2
    def createIPSecTunnels(self):
        self.step.genStep('Use CLI to create a new ipsec tunnel between appliances.')
        tunnel_names = ["gms_%s_%s" % (self.sps[0]['name'].upper(), self.sps[1]['name'].upper()),
                        "gms_%s_%s" % (self.sps[1]['name'].upper(), self.sps[0]['name'].upper())]
        self.spsessions[0].execute(
            "interface tunnel %s create %s %s 32 auto gre" % (tunnel_names[0], self.spa_wan0, self.spb_wan0))
        self.spsessions[0].execute("interface tunnel %s ipsec preshared-key 12345678" % tunnel_names[0])
        self.spsessions[0].execute("interface tunnel %s ipsec enable" % tunnel_names[0])
        self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_names[0])
        self.spsessions[1].execute(
            "interface tunnel %s create %s %s 32 auto gre" % (tunnel_names[1], self.spb_wan0, self.spa_wan0))
        self.spsessions[1].execute("interface tunnel %s ipsec preshared-key 12345678" % tunnel_names[1])
        self.spsessions[1].execute("interface tunnel %s ipsec enable" % tunnel_names[1])
        self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_names[1])
        return tunnel_names

    def __addLanRoutes(self):
        # LAN routes provide next-hop addresses for traffic going to LAN-side networks that are not directly connected to an in-line (bridge mode) appliance.
        self.step.genStep('Add LAN route on appliance A')
        self.spsessions[0].execute("subnet 0.0.0.0/0 nexthop %s dir from-wan" % self.tga['datapath_ip'].strip())
        self.spsessions[0].execute("subnet 0.0.0.0/0 nexthop %s metric 51" % self.tga['datapath_ip'].strip())
        time.sleep(3)

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def verifyFlowsDetails(self, priority='10', other_app='no'):
        self.__clearFlows()
        app = 'B'
        other_app = 'yes'
        self.step.genStep('Verify Flow details[port: %s]: Optimization policy: map1 and priority:%s on Appliance %s' % (
        self.port, priority, app))
        json_data = {}
        for i in range(10):
            self.step.genStep('Loop [%s]----Verify flow details.' % (i))
            self.sendOpensslCommand()
            time.sleep(20)
            json_data = self.getFlowDetailRest(col=45, val=self.server_name, other_app=other_app)
            if json_data != {}:
                if "Optimization" in list(json_data.keys()):
                    json_data = json_data['Optimization']['Optimization']
                self.step.genInfo(json_data)
                if self.boostEnable:
                    json_data["Priority in Map"] = re.sub(r'\s.*\)', '', json_data["Priority in Map"])
                    self.step.genInfo('Actual map:%s ,priotity:%s' % (json_data['Map Name'], json_data["Priority in Map"]))
                    self.step.genInfo('Expected map:map1 ,priotity:%s' % priority)
                    assert_true(json_data['Map Name'] == 'map1')
                    assert_true(json_data["Priority in Map"] == priority)
                self.step.genStep(
                    'Verify the Header Compression[%s] in the flow details' % self.exp_header_compression_val_in_flow)
                self.step.genInfo("Actual Header Compression: %s. Expected Header Compression: %s" % (
                    json_data['Header Compression'], self.exp_header_compression_val_in_flow))
                assert_equal(json_data['Header Compression'], self.exp_header_compression_val_in_flow)
                return True
            self.step.genInfo('Wait for 5 seconds.')
            time.sleep(5)
        return False

    def sendOpensslCommand(self):
        self.step.genInfo('Clear the local DNS cache on tgb')
        self.tgb['tgsess'].execute('/etc/init.d/nscd restart')
        self.step.genInfo("Using command:openssl s_client -connect %s:%s " % (self.server_name, self.port))
        self.tgb['tgsess'].execute(
            "openssl s_client -connect %s:%s > /tmp/openssl_output.txt &" % (self.server_name, self.port))
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)
        self.step.genInfo("%s" % self.tgb['tgsess'].execute("cat /tmp/openssl_output.txt"))

    def abortOpensslFlows(self):
        self.step.genStep('Abort send traffics by command: killall openssl')
        self.tgb['tgsess'].execute('killall openssl')
        self.tga['tgsess'].execute('killall openssl')

    def __clearFlows(self):
        for i, sess in enumerate(self.spsessions):
            sess.execute('active-flows reset-all')
        time.sleep(3)

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Add Opt policy on appliance %s " % (app))
            sess.execute('opt-map map1 10 match app %s' % self.app_def)
            self.step.genStep('Configure IP Header Compression')
            ip_header_compression = "enable"
            if self.opt_policy_header_compression == "No":
                ip_header_compression = 'disable'
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header %s tcp enable' % ip_header_compression)
        time.sleep(3)

    def getApplianceID(self, appliance_name):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'].lower() == appliance_name.lower():
                nepk = app['nePk']
        return nepk

    def verifyTunnelsUpCount(self, sess, max_tun, loops=60, interval=15, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify expected number of tunnels are present and up/active.")
        for i in range(loops):
            sess.execute("no cli session paging enable")
            response = sess.execute("show tunnel summary")
            count2 = len(re. findall(r'Up -.*0.0.0.0', response))
            count1 = len(re. findall(r'Up -', response))
            if passthroughinclude:
                count = count1
                logging.info("%s tunnels are created and up/active." % count)
            else:
                count = count1 - count2
                logging.info("%s tunnels are created and up/active." % count)
            if count == max_tun:
                return
            time.sleep(interval)
        assert_true(False, "Expected number of up tunnels are not setup.")

    def configureBIO(self):
        BIO = self.BIOName
        BIOdetail = {'name': self.BIOName,
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': self.boostEnable,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"]},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")
        sps = self.sps
        overlays = self.gmsrest.getOverlays()
        overlay_id = str([x for x in overlays if x['name'] == BIO][0]['id'])
        for sp in sps:
            appliance_id = str(self.getApplianceID(sp['name']))
            self.gmsrest.addApplyOverlays(nepk=appliance_id, overlayid=overlay_id)
        self.step.genInfo("Overlay applied to appliances")
        self.step.genInfo("Waiting for Overlay to get applied to appliances")
        time.sleep(60)
        self.step.genStep("Overlay %s applied to Appliances" % BIO)
        self.verifyTunnelsUpCount(self.spsessions[0], 2, loops=30, interval=15, passthroughinclude=False)

    def configRoutePolicy(self):
        # Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match app %s' % self.app_def)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match app %s' % self.app_def)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def configure_global_ipheader_compression_flag(self, spsess, flag=''):
        if not flag:
            flag = self.global_header_compression_flag
        cmd = "internal set modify - /cn/tunneld/system/config/iph_compression value bool %s" % flag
        spsess.execute(cmd)
        return

    def verify_global_ipheader_compression_flag(self, spsess, exp_flag=''):
        cmd = "internal q i s /cn/tunneld/system/config"
        output = spsess.execute(cmd)
        if not exp_flag:
            exp_flag = self.global_header_compression_flag
        if "/cn/tunneld/system/config/iph_compression = %s" % exp_flag in output:
            return True
        return False

    def configure_boost(self, boostBW):
        for sp in self.sps:
            dep_profile = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            dep_profile['sysConfig']['license']['ecBoostBW'] = boostBW
            appliancePostBySp(RestURL.DEPLOYMENT, dep_profile, sp)
        return

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.abortOpensslFlows()
            self.step.genStep("Removing applied overlays from the appliances and deleting the overlay")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.step.genStep('Delete route policy on both appliance')
            deleteRoutePolicies(self.spsessions[0])
            deleteRoutePolicies(self.spsessions[1])
            deleteOptPolicies(self.spsessions[0])
            deleteOptPolicies(self.spsessions[1])
            self.step.genStep('delete added ipsec tunnels between appliances.')
            tunnel_names = ["gms_%s_%s" % (self.sps[0]['name'].upper(), self.sps[1]['name'].upper()),
                            "gms_%s_%s" % (self.sps[1]['name'].upper(), self.sps[0]['name'].upper())]
            self.spsessions[0].execute("no interface tunnel %s" % tunnel_names[0])
            self.spsessions[1].execute("no interface tunnel %s" % tunnel_names[1])
            self.configure_boost(self.boostBW)
            self.configure_global_ipheader_compression_flag(self.spsessions[1], flag="true")
            self.step.genStep('Delete LAN route on appliance A')
            self.spsessions[0].execute('no subnet 0.0.0.0/0 nexthop %s' % self.tga['datapath_ip'].strip())
            closeWanemCliSession(self.wanemsession)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
