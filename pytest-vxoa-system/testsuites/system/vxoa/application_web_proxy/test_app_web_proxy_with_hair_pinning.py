import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.hairpin_sk,
    pytest.mark.test_app_web_proxy_with_hair_pinning
]
class TestWebProxyWithHairPinning(TestCase):
    """
    VXOA-41530:ILRM,check interaction with Internal hair pin flows
    author: Roxanne
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps_name = ['sk-vxa1', 'sk-vxb1', 'sk-vxc1']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['sk-tgc4', 'sk-tgb4']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.fCli = FlowsCli()
        # vxa wan0
        self.spa_wan0 = self.tb_para['vxa1-wan0-ip']
        # vxa lan0
        self.spa_lan0 = self.tb_para['vxa1-lan0-ip']
        # vxb bvi0
        self.spb_bvi0 = self.tb_para['vxb1-bvi0-ip']
        # vxc wan0
        self.spc_wan0 = self.tb_para['vxc1-wan0-ip']
        # tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['c2a', self.spc_wan0, self.spa_wan0, 2],
            ['b2a', self.spb_bvi0, self.spa_wan0, 1],
            ['a2c', self.spa_wan0, self.spc_wan0, 0],
            ['a2b', self.spa_wan0, self.spb_bvi0, 0]
        ]
        # tunnels count
        self.tunnels_count = [2, 1, 1]

        self.localproxyhost = self.tgs[1]['datapath_ip']  # tgb4 as local proxy server, tgb4-eth1
        self.localproxyport = "8888"
        self.local_app = self.drive_data['application'][0]
        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0388'))):
            self.local_app = self.drive_data['application'][5]
        self.local_domain = self.drive_data['domain'][0]

        self.beyond821 = compareApplianceVersion(self.spsessions[0], '8.2.1')
        if self.beyond821:
            self.advertize = ""
        else:
            self.advertize = "advertize enable"

    def __configSubnet(self):
        self.step.genStep("Add subnet for tg")
        src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0/24'
        self.spsessions[2].execute('subnet %s %s' % (src_tg_subnet, self.advertize))
        self.spsessions[2].execute('subnet %s nexthop %s' % (src_tg_subnet, self.tb_para['VR17-G1']))
        dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tgb4-eth1"])[0] + '0/24'
        self.spsessions[1].execute('subnet %s %s' % (dst_tg_subnet,self.advertize))
        self.spsessions[1].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR11-G1']))

    def __restoreSubnet(self):
        self.step.genStep("Restore subnet for tg")
        src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0/24'
        self.spsessions[2].execute('no subnet %s nexthop %s' % (src_tg_subnet, self.tb_para['VR17-G1']))
        dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tgb4-eth1"])[0] + '0/24'
        self.spsessions[1].execute('no subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR11-G1']))

    def __configRoute(self):
        self.step.genStep("tgb4 should go eth0 as default route, and configure eth1")
        self.tgs[1]['tgsess'].execute("ip route delete default")
        self.tgs[1]['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_0495') + " dev eth0"))
        self.tgs[1]['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1070') + "/24 via " + lab_credentials.get('ip_1063') + " dev eth1"))

    def __restoreRoute(self):
        self.step.genStep("tgb4 should restore eth1 as default route")
        self.tgs[1]['tgsess'].execute("ip route delete default")
        self.tgs[1]['tgsess'].execute(("ip route delete " + lab_credentials.get('ip_1070') + "/24 via " + lab_credentials.get('ip_1063') + " dev eth1"))
        self.tgs[1]['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_1063') + " dev eth1"))

    def test_app_web_proxy_with_hair_pinning(self):
        self.__configRoute()
        self.__configSubnet()
        # set vxa as hub appliance
        self.__setHubAppliance(0)
        # enable subnet sharing
        self.__configSubnetSharing('enable')
        # route policies auto optimized
        self.__removeExistRoutePolicies()
        # config tunnels
        self.__configTunnels()
        # erase network memory
        self.__systemNetworkMemoryErase()
        # enable http snooping
        self.__enableHttpSnooping()

        self.clearFlows()

        self.startProxyStatus()
        # send http traffic
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport)
        self.abortTraffic()

        self.local_domain = self.drive_data['domain'][1]
        # send https traffic
        self.clearFlows()
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport)
        self.abortTraffic()

    def __configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status.capitalize(), self.sps_name[num]))
            configSubnetsSharing(sess, status)
            configLocalSubnetsSharing(sess, status)

    def __setHubAppliance(self, sp):
        # remove subnects 0.0.0.0/0 from all the other sps
        self.step.genStep(("Remove subnets 0.0.0.0/0 from all the other sps"))
        for num, sess in enumerate(self.spsessions):
            sess.execute(('no subnet 0.0.0.0/0'))
        if sp == 0:
            # set given sp as hub and advertising 0.0.0.0/0
            self.step.genStep(("set %s as hub and advertising 0.0.0.0/0") % self.sps_name[sp])
            self.spsessions[sp].execute(('subnet 0.0.0.0/0 %s') % self.advertize)

    def __removeExistRoutePolicies(self):
        self.step.genStep('Remove original route policies')
        for sess in self.spsessions:
            deleteRoutePolicies(sess)

    def __configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        # Create new ones
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sps_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    # sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num, sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sps_name[num]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count("passThrough_")
                count = count1 - count2
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == exp_count:
                    break
                time.sleep(10)
            assert_equal(count, exp_count)

    def __systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
            sess.execute("write memory")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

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
        for i in range(5):
            detailsAll = self.getFlowDetailRestAll(self.tgs[0]['datapath_ip'], dst_ip, port, exp_application, self.sps[0])
            if detailsAll !={}:
                assert_true(detailsAll.__len__() == 2)
                for details in detailsAll:
                    # web proxy detected
                    act_detected = details['General']['Stats']['Web Proxy Detected']
                    self.step.genInfo(
                        "Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'Yes'))
                    assert_equal(act_detected, 'Yes')

                    # wan routing
                    act_wan_routing = details['General']['Route']['WAN routing']
                    self.step.genInfo(
                        "Verify flow details-WAN routing: Actual: %s, Expected: %s or %s." % (
                        act_wan_routing, self.tunnels[2][0], self.tunnels[3][0]))
                    assert_true(act_wan_routing == self.tunnels[2][0] or act_wan_routing == self.tunnels[3][0])

                    # lan routing
                    act_wan_routing = details['General']['Route']['LAN routing']
                    self.step.genInfo(
                        "Verify flow details-LAN routing: Actual: %s, Expected: %s or %s." % (
                        act_wan_routing, 'HAIRPIN1', 'HAIRPIN2'))
                    assert_true(act_wan_routing == 'HAIRPIN1' or act_wan_routing == 'HAIRPIN2')
                break

            else:
                time.sleep(5)

    def getFlowDetailRestAll(self, src_ip, dst_ip, port, app, sp):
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
        flowsAll = \
            [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])
                             and app == x[3]]
        self.flowdetailAll = []
        for flow in flowsAll:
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
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            self.step.genInfo("Flow Detail Rest info: %s" % details)
            self.flowdetailAll.append(details)
        return self.flowdetailAll

    def startProxyStatus(self):
        self.tgs[1]['tgsess'].execute("service tinyproxy stop")
        time.sleep(5)
        self.tgs[1]['tgsess'].execute("service tinyproxy start")

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.step.genStep(('Remove subnet 0.0.0.0/0 from all appliances.'))
            self.__setHubAppliance(-1)
            self.__restoreRoute()
            self.__restoreSubnet()
            self.abortTraffic()
            self.clearProxyAddress()
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
