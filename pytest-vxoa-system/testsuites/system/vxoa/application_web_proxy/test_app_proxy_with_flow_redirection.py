import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.hairpin_sk,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_proxy_with_flow_redirection
]
class TestWebProxyWithFlowRedirection(TestCase):
    """
    VXOA-41528:ILRM,check interaction with flow re-direction
    author: Roxanne
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps_name = ['sk-vxb1', 'sk-vxb2', 'sk-vxc1']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['sk-tgc4', 'sk-tgb4']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # mgmt1
        self.spb_mgmt1 = self.tb_para['vxb1-mgmt1-ip']
        self.spf_mgmt1 = self.tb_para['vxb2-mgmt1-ip']
        # bvi0
        self.spb_bvi0 = self.tb_para['vxb1-bvi0-ip']
        self.spf_bvi0 = self.tb_para['vxb2-bvi0-ip']
        self.spc_wan0 = self.tb_para['vxc1-wan0-ip']
        # bvi1
        self.spb_bvi1 = self.tb_para['vxb1-bvi1-ip']
        self.spf_bvi1 = self.tb_para['vxb2-bvi1-ip']
        # Tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['b2c', self.spb_bvi0, self.spc_wan0, 0],
            ['f2c', self.spf_bvi0, self.spc_wan0, 1],
            ['c2b', self.spc_wan0, self.spb_bvi0, 2],
            ['c2f', self.spc_wan0, self.spf_bvi0, 2]
        ]
        # verify tunnels
        self.exp_tn = [1, 1, 2]
        # Route Policies
        self.routeMaps = [
            # [Priority, Match Cirteria IP Source, Match Cirteria IP Dest, Destination, Fallback, Appliance]
            [10, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip'], 'tunnel f2c', 'pass-through', 1],
            [10, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], 'tunnel c2f', 'pass-through', 2],
        ]

        self.flowRedirections = {
            'mgmt1': [self.spf_mgmt1, self.spb_mgmt1],
            'bvi0': [self.spf_bvi0, self.spb_bvi0, self.tb_para['VR8-G2'], self.tb_para['VR8-G4']],
            'bvi1': [self.spf_bvi1, self.spb_bvi1, self.tb_para['VR9-G2'], self.tb_para['VR9-G4']]
        }

        self.localproxyhost = self.tgs[1]['datapath_ip']  # tgb4 as local proxy server, tgb4-eth1
        self.localproxyport = "8888"
        self.local_app = self.drive_data['application'][3]
        self.local_domain = self.drive_data['domain'][0]

        self.beyond821 = compareApplianceVersion(self.spsessions[0], '8.2.1')
        if self.beyond821:
            self.advertize = ""
        else:
            self.advertize = "advertize enable"

    def __configRoute(self):
        self.step.genStep("tgb4 should go eth0 as default route, and configure eth1")
        self.tgs[1]['tgsess'].execute(("ip route delete default via " + lab_credentials.get('ip_1063') + " dev eth1"))
        self.tgs[1]['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_0495') + " dev eth0"))
        self.tgs[1]['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1070') + "/24 via " + lab_credentials.get('ip_1063') + " dev eth1"))

    def __restoreRoute(self):
        self.step.genStep("tgb4 should restore eth1 as default route")
        self.tgs[1]['tgsess'].execute(("ip route delete default via " + lab_credentials.get('ip_0495') + " dev eth0"))
        self.tgs[1]['tgsess'].execute(("ip route delete " + lab_credentials.get('ip_1070') + "/24 via " + lab_credentials.get('ip_1063') + " dev eth1"))
        self.tgs[1]['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_1063') + " dev eth1"))

    def test_app_proxy_with_flow_redirection(self):
        self.__configRoute()
        self.__configSubnet()
        # enable http snooping
        self.__enableHttpSnooping()
        self.__configSubnetSharing('enable')
        # Config Tunnels
        self.__configTunnels()
        # Config Route Policies
        self.__configRoutePolicies()
        # Test Flow Redirection on different interfaces
        for interface in self.flowRedirections:
            self.step.genStep("Test Flow Redirection on interface: %s" % interface)
            # Config Flow Redirection
            self.__configFlowRedirection(0, interface)
            self.__configFlowRedirection(1, interface)
            # Verify Cluster State
            self.__verifyClusterState(0, interface)
            self.__verifyClusterState(1, interface)
            # Erase network memory
            self.__systemNetworkMemoryErase()
            # Send Traffic
            self.step.genStep("Launch traffic and ensure redirected to the attached appliance(s) accordingly.")
            self.clearFlows()
            # send http traffic
            self.sendTrafficThroughLocalProxyServer()
            self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport)
            # Verify Flow Redirection
            self.__verifyFlowRedirection(0, 1, 1)
            self.__verifyFlowRedirection(1, 0, 1)
            # Sleep 5 seconds
            self.step.genStep("Sleep 5 seconds")
            time.sleep(5)
            self.abortTraffic()

            self.local_domain = self.drive_data['domain'][1]
            # send https traffic
            self.local_app = self.drive_data['application'][1]
            self.sendTrafficThroughLocalProxyServer()
            self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport)
            self.abortTraffic()

    def __configSubnet(self):
        self.step.genStep("Add subnet for tg")
        src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0/24'
        self.spsessions[2].execute('subnet %s %s' % (src_tg_subnet, self.advertize))
        self.spsessions[2].execute('subnet %s nexthop %s' % (src_tg_subnet, self.tb_para['VR17-G1']))
        self.spsessions[2].execute('subnet %s nexthop %s dir from-wan' % (src_tg_subnet, self.tb_para['VR17-G1']))
        dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tgb4-eth1"])[0] + '0/24'
        self.spsessions[0].execute('subnet %s %s' % (dst_tg_subnet, self.advertize))
        self.spsessions[0].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR11-G1']))
        self.spsessions[0].execute('subnet %s nexthop %s dir from-wan' % (dst_tg_subnet, self.tb_para['VR11-G1']))
        self.spsessions[1].execute('subnet %s %s' % (dst_tg_subnet, self.advertize))
        self.spsessions[1].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR11-G2']))
        self.spsessions[1].execute('subnet %s nexthop %s dir from-wan' % (dst_tg_subnet, self.tb_para['VR11-G2']))

    def __restoreSubnet(self):
        self.step.genStep("Restore subnet for tg")
        src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0/24'
        self.spsessions[2].execute('no subnet %s nexthop %s' % (src_tg_subnet, self.tb_para['VR17-G1']))
        dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tgb4-eth1"])[0] + '0/24'
        self.spsessions[0].execute('no subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR11-G1']))
        self.spsessions[1].execute('no subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR11-G2']))

    def __configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status.capitalize(), self.sps_name[num]))
            configSubnetsSharing(sess, status)
            configLocalSubnetsSharing(sess, status)

    def __configTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sps_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        for i,sess in enumerate(self.spsessions):
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (self.exp_tn[i], self.sps_name[i]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count("passThrough_")
                count = count1 - count2
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == self.exp_tn[i]:
                    break
                time.sleep(10)
            assert_equal(count, self.exp_tn[i])

    def __configRoutePolicies(self):
        for num,sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Route Policies on %s.' % self.sps_name[num])
            deleteRoutePolicies(sess)
            self.step.genStep('Add new Route Policies on %s.' % self.sps_name[num])
            for rp in self.routeMaps:
                if rp[-1] == num:
                    route_idx = 'route-map map1 %s ' % rp[0]
                    scr_ip = re.findall(r'.*\.', rp[1])[0] + '0/24'
                    dst_ip = re.findall(r'.*\.', rp[2])[0] + '0/24'

                    route_mat = "match matchstr src_ip:%s,dst_ip:%s" % (scr_ip, dst_ip)
                    route_dst = 'set %s ' % rp[3]
                    route_fb = "if-down %s" % rp[4] if rp[3] else ""
                    sess.execute(route_idx + 'comment ""')
                    sess.execute(route_idx + route_mat)
                    sess.execute(route_idx + route_dst + route_fb)
                    sess.execute('show route-map map1')

    def __systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
            sess.execute("write memory")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def __configFlowRedirection(self, sp, interface):
        self.__clearOldClusterPeer(sp)
        self.__clearClusterSubnet(sp)
        self.step.genStep("Enable Flow Redirection on %s on %s" % (interface, self.sps_name[sp]))
        self.spsessions[sp].execute('cluster interface %s' % interface)
        self.spsessions[sp].execute('cluster peer %s' % self.flowRedirections[interface][sp])
        if interface == 'mgmt1':
            self.spsessions[sp].execute('no interface %s shutdown' % interface, timeout=15)
        else:
            self.__configClusterSubnet(sp, interface)
        self.spsessions[sp].execute('flow-redirection enable')

    def __configClusterSubnet(self, sp, interface):
        self.step.genStep("Config subnet and nexthop for cluster interface, or cluster peer will be Unreachable")
        cluster_sn = self.flowRedirections[interface][sp]
        cluster_nh = self.flowRedirections[interface][sp-2]
        self.spsessions[sp].execute('subnet %s/32 %s' % (cluster_sn, self.advertize))
        self.spsessions[sp].execute('subnet %s/32 nexthop %s' % (cluster_sn,cluster_nh))
        self.spsessions[sp].execute('subnet %s/32 nexthop %s dir any' % (cluster_sn,cluster_nh))

    def __clearClusterSubnet(self, sp, except_if='mgmt1'):
        for interface in self.flowRedirections:
            if interface != except_if:
                self.step.genStep("Clear up added subnet for cluster")
                cluster_sn = self.flowRedirections[interface][sp]
                cluster_nh = self.flowRedirections[interface][sp-2]
                self.spsessions[sp].execute('no subnet %s/32' % cluster_sn)
                self.spsessions[sp].execute('no subnet %s/32 nexthop %s' % (cluster_sn,cluster_nh))

    def __clearOldClusterPeer(self, sp):
        self.step.genStep("Clear old cluster peer on %s" % self.sps_name[sp])
        for fr in self.flowRedirections:
            self.spsessions[sp].execute('no cluster peer %s' % self.flowRedirections[fr][sp])

    def __verifyClusterState(self, sp, interface, loops=10, interval=10):
        self.step.genStep("Verify Cluster State on %s" % self.sps_name[sp])
        cluster_if = ''
        cluster_ok = 0
        # Wait untill the peer state is OK
        for i in range(loops):
            response = self.spsessions[sp].execute('show cluster')
            cluster_if = re.findall(r'Cluster interface:\s*(\w+)', response, re.M)[0]
            cluster_ok = response.count('OK')
            if cluster_ok >= 1:
                break
            time.sleep(interval)
        assert_equal(cluster_if, interface)
        assert_true(cluster_ok >= 1)

    def __verifyFlowRedirection(self, sp, from_to, expected_flow):
        fr_str = 'To Owner' if from_to == 1 else 'From Peer'
        self.step.genStep("Verify Flow Redirection %s on %s" % (fr_str, self.sps_name[sp]))
        output = self.spsessions[sp].execute('show flow-redirection')
        fr_num = int(re.findall(r'TOTAL:\s*(\w+)', output, re.M)[from_to])
        self.step.genStep("TOTAL Flows of Flow Redirection: %s" % fr_num)
        assert_true(fr_num >= expected_flow)

    def __enableHttpSnooping(self, enable=True):
        action = "enable" if enable else "disable"
        self.step.genStep('Enable/Disable Http(s)Snooping')
        for i in range(3):
            self.spsessions[i].execute('dns cache http %s' % action)

    def clearProxyAddress(self):
        for i, sess in enumerate(self.spsessions):
            self.step.genStep('Clear proxy-ip-address table on appliance %s' % self.sps_name[i])
            sess.execute("clear proxy-ip-addresses")
            response = sess.execute("show proxy-ip-addresses")
            assert_true(self.localproxyhost not in response)

    def sendTrafficThroughLocalProxyServer(self):
        self.step.genStep("Send http flow")
        self.tgs[0]['tgsess'].execute('nohup curl --limit-rate 10B -x %s:%s %s &' % (self.localproxyhost, self.localproxyport, self.local_domain))
        self.step.genInfo('curl --limit-rate 10B -x %s:%s %s' % (self.localproxyhost, self.localproxyport, self.local_domain))

        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep('abort http flow')
        self.tgs[0]['tgsess'].execute("killall curl")

    def clearFlows(self):
        for i in range(3):
            self.spsessions[i].execute('active-flows reset-all')
        time.sleep(3)

    def verifyFlow(self, exp_application, dst_ip, port):
        details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], dst_ip, port, exp_application, self.sps[2])['General']
        # web proxy detected
        act_detected = details['Stats']['Web Proxy Detected']
        self.step.genInfo("Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'Yes'))
        assert_equal(act_detected, 'Yes')

    def getFlowDetailRest(self, src_ip, dst_ip, port, app, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s, app: %s)." % (src_ip, dst_ip, port, app))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
            [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])
                             and app == x[3]][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.abortTraffic()
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
            deleteTunnel(self.spsessions)
            self.__restoreRoute()
            self.__restoreSubnet()
            self.clearProxyAddress()
            clearAllTgInfos(self.tgs)
            self.__clearOldClusterPeer(0)
            self.__clearOldClusterPeer(1)
            self.__clearClusterSubnet(0)
            self.__clearClusterSubnet(1)
            for sess in self.spsessions:
                sess.execute('cluster interface mgmt1')
                sess.execute('flow-redirection disable')
                sess.execute("write memory")
                sess.close()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)