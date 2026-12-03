import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
#from testsuites.system.common.system_helpers import ChangeApplianceModeHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

class SystemVxoaIPSLAHTTPTemp(FlowsHelpers,DhcpHelpers):
    """
    Steps of this template:
    1. Enable subnet on both appliances
    2. Configure HTTP IP SLA rule
    3. Verify HTTP IPSLA up
    4. Shut down HTTP service on tg/wanem
    5. Check if HTTP IPSLA down
    6. Start up HTTP Service on tg/wanem
    7. Check if HTTP IPSLA up again
    8. Restore the original Settings
    author: ytan
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        self.attributes_type = None
        self.up_action = None
        self.dn_action = None
        self.monitor_type = None
        self.action_port = None
        self.delta  = None
        self.inc_prio = None
        self.default_prio = None

        #Overload the 'after' method for some special cases
    def after(self):
        pass

    def before(self):
        pass

    def removeAllIPSLA(self):
        self.sess.execute("no cli session paging enable")
        output = self.sess.execute("show running-config")
        lines_ipsla = [x for x in output.split('\r\n') if x.strip().startswith('ip-tracking')]
        if len(lines_ipsla) > 0:
            self.step.genInfo("There is IPSLA in system now, we need to remove them before testing.")
            for line in lines_ipsla:
                self.sess.execute("no %s" % " ".join(line.split()[:3]))

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnel_names = []

        self.url = lab_credentials.get('ipsla_host')
        #self.testbed_eth0_gateway = "<redacted-ip>"

        self.proxy_address = ""
        self.user_agent = ""
        self.proxy_port = 0
        self.http_request_timeout = 30
        self.interface = None
        self.keep_alive_interval = 30
        self.mark_up_after_x_succeed = 2
        self.mark_down_after_x_Failed = 1
        self.monitor_sampling_interval = 30

        self.down_action = None
        self.up_action = None
        self.comment = ""
        self.metric_default = 50

        self.tCli = TunnelsCli()

        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond901 = compareApplianceVersion(self.spsessions[0], "9.0.1")
        self.beyond833 = compareApplianceVersion(self.spsessions[0], "8.3.3")

        if self.beyond818:
            self.step.genStep('Starting to test the function of IP SLA.')
        else:
            self.step.genStep('Stoping testing the function of IP SLA because no IP SLA on this version.')
            sys.exit(0)

        self.sess = self.spsessions[0]

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        if self.tb_para['testbed_type'] == 'hardware':
            self.tgs_info = createSpecificTgInfos(['autopfb-tga1', 'autopfb-tga2', 'autopfb-tgb1', 'autopfb-tgb2'],
                                                  params_match_rule='full')
            self.lan0 = 'tlan0'
            self.wan0 = 'twan0'
            self.lan1 = 'tlan1'
            self.wan1 = 'twan1'
            self.testbed_eth0_gateway = (lab_credentials.get('ip_2133'))
            self.action_port = 't' + self.action_port
            if (self.monitor_port == 'lan0') or (self.monitor_port == 'wan0'):
                self.monitor_port ='t' + self.monitor_port
        else:
            self.tgs_info = createSpecificTgInfos(['autoul-tga1', 'autoul-tga2', 'autoul-tgb1', 'autoul-tgb2'],
                                                  params_match_rule='full')
            #self.testbed_eth0_gateway = "<redacted-ip>"
            self.testbed_eth0_gateway =self.drive_data['mgmt_gw'][0]
            self.lan0 = 'lan0'
            self.wan0 = 'wan0'
            self.lan1 = 'lan1'
            self.wan1 = 'wan1'

        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tga2 = self.tgs_info[1]  # Traffic Generator A2
        self.tgb = self.tgs_info[2]  # Traffic Generator B
        self.tgb2 = self.tgs_info[3]  # Traffic Generator B

        self.route_sess = self.tga['tgsess'] # This configured for tga/wanem1 session which needs to configure post routing and forward
        self.init()


    def getIPbyDomainName(self, sess, domain_name=""):
        ipPattern = re.compile('\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')
        output = sess.execute("ping %s -c 3" % domain_name)
        return re.findall(ipPattern, output)[0]

    def createTunnels(self):
        for i,sess in enumerate(self.spsessions):
            local_ip = ''
            remote_ip = ''
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            if i == 0:
                local_ip = self.tb_para['vxa-wan0-ip']
                remote_ip = self.tb_para['vxb-wan0-ip']
            else:
                local_ip = self.tb_para['vxb-wan0-ip']
                remote_ip = self.tb_para['vxa-wan0-ip']
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            self.tunnel_names.append(name)
            sess.execute("interface tunnel %s create %s %s 32 auto udp" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)

        self.step.genStep("Verify tunnel(s) is up.")
        assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], self.tunnel_names[0]))

    def configureRoute(self, status = True):
        if status:
            resp = self.route_sess.execute("ip route add default via %s dev eth0" % self.testbed_eth0_gateway,timeout=200)
            self.step.genInfo(" response is : %s " %resp)
            self.route_sess.execute("echo 1 > /proc/sys/net/ipv4/ip_forward",timeout=200)
            self.step.genInfo(" cat /proc/sys/net/ipv4/ip_forward response is : %s expected is : 1" %(self.route_sess.execute("cat /proc/sys/net/ipv4/ip_forward",timeout=200)))

            res = self.route_sess.execute("iptables -L -t nat -nv",timeout=200)
            if "MASQUERADE" in res:
                pass
            else:
                self.route_sess.execute("iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE",timeout=200)
        else:
            self.route_sess.execute("echo 0 > /proc/sys/net/ipv4/ip_forward",timeout=200)
            self.step.genInfo(" cat /proc/sys/net/ipv4/ip_forward response is : %s expected is : 0 " %(self.route_sess.execute("cat /proc/sys/net/ipv4/ip_forward",timeout=200)))

    def do_additionalwork(self):
        pass

    def systemVxoaIPSLATemp(self):
        self.removeAllIPSLA()

        self.before()
        self.configHTTPIPSLA()
        self.do_additionalwork()
        self.configureRoute(status = True)
        self.step.genStep('First time, Verify IPSLA is Up')
        time.sleep(60)
        self.checkIPSLAStateUp()
        time.sleep(30)
        self.checkUpResults()

        self.step.genStep('Second time, Change configuration to cause IPSLA Down')
        self.configureRoute(status = False)
        time.sleep(80)
        self.checkIPSLAStateDown()
        time.sleep(30)
        self.checkDownResults()

        self.step.genStep('Third time, Restore configuration to cause IPSLA Up again')
        self.configureRoute(status = True)
        time.sleep(50)
        self.checkIPSLAStateUp()
        time.sleep(30)
        self.checkUpResults()
        self.after()

    def configNexthopForLan(self, sps, eth1_ip = ("0.0.0.0"), interface_name='lan0'):
        #"interface tunnel nexthop_<redacted-ip>_lan0 create <redacted-ip> 0.0.0.0 0 unshaped no_encap"
        self.step.genInfo("Configure nexthop for IPSLA.")
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"][0]["wanNexthop"] = eth1_ip
                break

        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deploy, sps)
        self.step.genInfo(ret)

    def configNexthopForSubLan(self, sps, eth1_ip=("0.0.0.0"), interface_name='lan0'):
        self.step.genInfo("Configure nexthop for sub interface with IPSLA.")
        is_Lan = False
        if interface_name.startswith("lan"):
            is_Lan = True
        json_data = {
          "ip":  self.sub_interface_ip,
          "mask": "24",
          "vlan": "",
          "subif": None,
          "wanNexthop": eth1_ip,
          "wanSide": not is_Lan,
          "lanSide": is_Lan,
          "dhcp": False,
          "harden": 0,
          "behindNAT": "none",
          "label": "",
          "maxBW": {},
          "zone": 0
        }
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"].append(json_data)
                break
        self.step.genInfo(self.deploy)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deploy, sps)
        self.step.genInfo(ret)

    def unConfigNexthopForSubLan(self, sps, eth1_ip=("0.0.0.0"), interface_name='lan0'):
        self.step.genInfo("Remove sub interface with IPSLA.")
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i, ip in enumerate(mIf["applianceIPs"]):
                    if ip["ip"] == self.sub_interface_ip and ip["wanNexthop"] == eth1_ip:
                        mIf["applianceIPs"].remove(ip)
                        break

        self.step.genInfo(self.deploy)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deploy, sps)
        self.step.genInfo(ret)

    def configNexthopForVLan(self, sps, eth1_ip=("0.0.0.0"), interface_name='lan0', label=""):
        self.step.genInfo("Configure nexthop for sub interface with IPSLA.")
        is_Lan = False
        if interface_name.startswith("lan"):
            is_Lan = True
        json_data = {
          "ip": self.vlan_interface_ip,
          "mask": "24",
          "vlan": self.tb_para['vxa-%s-vlan-id' % interface_name],
          "subif": None,
          "wanNexthop": eth1_ip,
          "wanSide": not is_Lan,
          "lanSide": is_Lan,
          "dhcp": False,
          "harden": 0,
          "behindNAT": "none",
          "label": label,
          "maxBW": {"outbound":2000}
        }
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"].append(json_data)
                break

        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deploy, sps)
        self.step.genInfo(ret)

    def unConfigNexthopForVLan(self, sps, eth1_ip=("0.0.0.0"), interface_name='lan0'):
        self.step.genInfo("Remove vlan interface with IPSLA.")
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i, ip in enumerate(mIf["applianceIPs"]):
                    if ip["ip"] == self.vlan_interface_ip and ip["wanNexthop"] == eth1_ip:
                        mIf["applianceIPs"].remove(ip)
                        break

        self.step.genInfo(self.deploy)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deploy, sps)
        self.step.genInfo(ret)

    def configNexthopForSubWan(self, sps, eth1_ip=("0.0.0.0"), interface_name='wan0'):
        self.step.genInfo("Configure nexthop for sub interface with IPSLA.")
        json_data = {
            "ip": self.tb_para['vxa-wan0-ip'][:-2] + "11/24",
            "mask": "24",
            "vlan": "",
            "subif": None,
            "wanNexthop": eth1_ip,
            "wanSide": True,
            "lanSide": False,
            "dhcp": False,
            "harden": 0,
            "behindNAT": "none",
            "label": "",
            "maxBW": {}
        }
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"].append(json_data)
                break

        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deploy, sps)
        self.step.genInfo(ret)

    def configNexthopForWLan(self, sps, eth1_ip=("0.0.0.0"), interface_name='wan0'):

        if self.tb_para['testbed_type'] == 'hardware':
            ip_wan_nexthop = (lab_credentials.get('ip_1105'))
        else:
            ip_wan_nexthop = (lab_credentials.get('ip_1085'))
        self.step.genInfo("Configure nexthop for sub interface with IPSLA.")
        json_data = {
            "ip": ip_wan_nexthop,
            "mask": "24",
            "vlan": "246",
            "subif": None,
            "wanNexthop": eth1_ip,
            "wanSide": True,
            "lanSide": False,
            "dhcp": False,
            "harden": 0,
            "behindNAT": "none",
            "label": "",
            "maxBW": {}
        }
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"].append(json_data)
                break

        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deploy, sps)
        self.step.genInfo(ret)

    def configHTTPIPSLA(self):
        self.step.genStep('Add IP SLA rule for HTTP Ping monitor on appliance.')
        # json_data = {
        #     "MGR_http-monitor_2": {
        #         "operation": {
        #             "OPR_http-monitor_3": {
        #                 "type": "http-monitor",
        #                 "http-monitor-url": "www.baidu.com",
        #                 "http-timeout": "60",
        #                 "ka": "90",
        #                 "up-thresh": "2",
        #                 "dn-thresh": "3",
        #                 "port-name": "lan0"
        #             }
        #         },
        #         "upAction": {
        #             "UP_ACTION_tun-dn_10": {
        #                 "type": "tun-up",
        #                 "tun-alias": "test_pt"
        #             }
        #         },
        #         "downAction": {
        #             "DN_ACTION_subnet-adv_4": {
        #                 "type": "tun-dn",
        #                 "tun-alias": self.pt_name
        #             }
        #         },
        #         "enable": True,
        #         "comment": "",
        #         "interval": "%d" % self.monitor_sampling_interval,
        #         "gms_marked": False
        #     }
        # }

        if self.attributes_type == 'vrrp-prio':
            if self.dec_prio != None:
                self.sess.execute('ip-tracking action %s attributes type=%s;port-name=%s;dec=%s' % (self.dn_action, self.attributes_type, self.action_port, self.dec_prio))
            else:
                self.sess.execute('ip-tracking action %s attributes type=%s;port-name=%s;inc=%s' % (self.dn_action, self.attributes_type, self.action_port, self.inc_prio))
        else:
            if self.attributes_type == 'subnet-rmv' or self.attributes_type == 'subnet-adv':
                self.sess.execute('ip-tracking action %s attributes type=%s;port-name=%s' % (self.dn_action, self.attributes_type, self.action_port))
                time.sleep(5)
            elif self.attributes_type == 'subnet-metric':
                self.sess.execute('ip-tracking action %s attributes type=%s;delta=%s' % (self.dn_action, self.attributes_type, self.delta))
                time.sleep(5)
            elif self.attributes_type == 'subnet-share':
                self.sess.execute('ip-tracking action %s attributes type=%s' % (self.dn_action, self.attributes_type))
                time.sleep(5)
            else:
                if self.attributes_type == self.drive_data['attributes_type'][4]:
                    self.sess.execute('ip-tracking action %s attributes type=%s;tun-alias=%s' % (self.dn_action, self.drive_data['attributes_type'][4], self.pt_name))
                    self.sess.execute('ip-tracking action %s attributes type=%s;tun-alias=%s' % (self.up_action, self.drive_data['attributes_type'][5], self.pt_name))
                    time.sleep(5)
                elif self.attributes_type == self.drive_data['attributes_type'][5]:
                    self.sess.execute('ip-tracking action %s attributes type=%s;tun-alias=%s' % (self.dn_action, self.drive_data['attributes_type'][5], self.pt_name))
                    self.sess.execute('ip-tracking action %s attributes type=%s;tun-alias=%s' % (self.up_action, self.drive_data['attributes_type'][4], self.pt_name))
                    time.sleep(5)

        self.sess.execute('ip-tracking manager %s attributes operation=%s;up-action=%s;dn-action=%s;interval=%s' % (self.mgr_http_monitor, self.opr_http_monitor, self.up_action, self.dn_action, self.monitor_sampling_interval))
        if self.monitor_port:
            self.sess.execute('ip-tracking operation %s attributes type=%s;http-monitor-url=%s;http-timeout=%d;ka=%d;up-thresh=%d;dn-thresh=%d;port-name=%s' %
                              (self.opr_http_monitor, self.monitor_type, self.url, self.http_request_timeout, self.keep_alive_interval, self.mark_up_after_x_succeed, self.mark_down_after_x_Failed, self.monitor_port))
            time.sleep(5)
        else:
            self.sess.execute('ip-tracking operation %s attributes type=%s;http-monitor-url=%s;http-timeout=%d;ka=%d;up-thresh=%d;dn-thresh=%d;port-label=%s' %
                (self.opr_http_monitor, self.monitor_type, self.url, self.http_request_timeout, self.keep_alive_interval, self.mark_up_after_x_succeed, self.mark_down_after_x_Failed, self.monitor_label_port))
            time.sleep(5)

    def getIPTrackingStatus(self):
        response = self.sess.execute("show ip-tracking ipsla-http-debug")
        #response = self.sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line and "State" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()

        return status

    def checkIPSLAStateUp(self, loop=120):
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify Oper Status to be Up' % i)
            status = self.getIPTrackingStatus()
            if self.beyond901 or self.beyond833:
                if "Final State" in status and status['Final State'] == 'UP':
                    self.step.genInfo("Oper Status is Up now")
                    return
                else:
                    time.sleep(5)
            else:
                if "State" in status and status['State'] == 'UP':
                    self.step.genInfo("Oper Status is Up now")
                    return
                else:
                    time.sleep(5)
        assert_true(False, "Status is not Up over %d times." % loop)

    def checkDownResults(self):
        pass

    def checkIPSLAStateDown(self, loop=120):
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify Oper Status to be Down' % i)
            status = self.getIPTrackingStatus()
            if self.beyond901 or self.beyond833:
                if "Final State" in status and status['Final State'] == 'DOWN':
                    self.step.genInfo("Oper Status is Down now")
                    return
                else:
                    time.sleep(10)
            else:
                if "State" in status and status['State'] == 'DOWN':
                    self.step.genInfo("Oper Status is Down now")
                    return
                else:
                    time.sleep(10)

        assert_true(False, "Status is not Down over %d times." % loop)

    def checkUpResults(self):
        pass

    def deleteIPSLARule(self):
        self.step.genStep('Delete IP SLA on appliance')
        self.sess.execute('no ip-tracking action %s' % self.dn_action)
        self.sess.execute('no ip-tracking action %s' % self.up_action)
        self.sess.execute('no ip-tracking manager %s' % self.mgr_http_monitor)
        self.sess.execute('no ip-tracking operation %s' % self.opr_http_monitor)

    def enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def createPassthroughTunnel(self, sess, from_ip = "", to_ip = ""):
        self.step.genStep('Create Passthrough Tunnel on appliance')
        sess.execute('no interface tunnel %s' % self.pt_name)
        sess.execute('wr m')
        time.sleep(10)
        sess.execute('interface tunnel %s create %s %s 32 auto no_encap' % (self.pt_name, from_ip, to_ip))
        sess.execute('interface tunnel %s admin up' % self.pt_name)
        time.sleep(2)

        response = sess.execute("show tunnel %s summary" % self.pt_name)
        count = response.count("Up - Active")
        if count == 1:
            self.step.genInfo("Passthrough tunnels are created and up/active.")
        else:
            assert_true(False, 'The passthrough tunnel is not UP.')

    def deletePassthroughTunnel(self):
        self.step.genStep('Delete Passthrough Tunnel on appliance')
        self.sess.execute('no interface tunnel %s' % self.pt_name)
        time.sleep(2)

    def getMetric(self, response):
        lines = response.splitlines()
        metrics = []
        for line in lines:
            if line.strip().startswith("10."):
                fields = line.split()
                if len(fields) > 2:
                    metrics.append(fields[1])
        return metrics


    def getVRRPstatus(self, interface):
        self.step.genStep('Get the current status of VRRP:')
        response = self.sess.execute('show vrrp brief')
        lines = response.split("\r\n")
        lines_count = len(lines)
        default_prio = None
        for j in range(lines_count):
            row = lines[j].strip().split()
            if len(row) > 0 and row[0] != "show" and row[0] != "Intf" and row[0] != "%" and row[0] == interface:
                if row[0]:
                    self.step.genStep('In group %s, Interface %s - Priority is %s, State is %s' % (row[1], row[0], row[8], row[6]))
                    if row[0] == interface:
                        default_prio = row[8]
                        break

        return default_prio

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def reboot(self):
        self.sess.execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.sess])
        self.step.genStep("Wait 45 seconds to reboot" )
        time.sleep(60)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.sess = self.spsessions[0]

    def tearDown_Case(self):
        if hasattr(self, "pt_name"):
            self.deletePassthroughTunnel()

    def tearDown(self):
        try:
            self.tearDown_Case()
            self.step.genStep('Restore all settings.')
            self.deleteIPSLARule()
            self.route_sess.execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
            self.wanemsessions[0].execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
            self.wanemsessions[1].execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)