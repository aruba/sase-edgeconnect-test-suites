import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.vrcli import *
# from templates.vxoa.system_vxoa_shaping_limits_temp import *
# from templates.vxoa.system_vxoa_shaping_limits_temp import SystemVxoaShapingLimitsTemp
import re


class SystemVxoaIpfZbfInterOp(SystemVxoaVRFTemp):
    """
        This is a template for IPF ZBF InterOperation testcases automation for TE-1250
        author: Pavan
        """

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.vrf_init()
        self.spsessions = self.allspsessions
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]


        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']

        self.beyond817 = compareApplianceVersion(self.spsessions[1], "8.1.7")
        self.beyond819 = compareApplianceVersion(self.spsessions[1], "8.1.9")
        self.beyond8200 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0367')))
        self.security_mode_text = ["Allow All", "Harden", "Stateful", "Stateful + SNAT"]
        self.security_modes = [0, 1, 2, 3]
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[2]

        #self.spsessions = [self.spsessions[0],self.spsessions[2]]

        # self.appliances=self.drive_data["appliances"]
        # self.HA_apps=self.drive_data["HA_appliances"]
        # self.tga_client_src_ip = self.tb_params['TGA-ETH1']
        # self.tgb_server_dst_ip = self.tb_params['TGB-ETH1']
        #
        # self.tga_client_src_ip_v6 = self.tb_params['TGA-ETH1-V6']
        # self.tgb_server_dst_ip_v6 = self.tb_params['TGB-ETH1-V6']
        #
        # # self.port = self.drive_data['tcp_port']
        # # #self.tg_ip = self.drive_data["tg_ip"]
        # #
        # # self.tg_names = self.drive_data['tg_names']
        # self.wanem_name = self.tb_params['PORTAL_ACCOUNT'] + '-wanem'
        # self.wanem_interfaces = self.drive_data['wanem_interfaces']
        #
        self.traffic_src1 = self.tb_params['PORTAL_ACCOUNT'] + '-wanem'
        self.traffic_dst1 = self.tb_params['PORTAL_ACCOUNT'] + '-TGB2'

        self.wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        ssh_private_key = None
        self.wanem_session = session.Wan_Emulator(self.wanems[0], ssh_private_key=ssh_private_key)


        self.tgs_name = [self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

        self.tga_client = self.wanem_session
        self.tgb_server = self.tgs[0]['tgsess']
        #
        # self.tg_srv_mtu = 9000
        # self.tg_cli_mtu = 9000
        #
        # self.mtu_lan0_tg_wanem_eth1 = 9000
        # self.mtu_lan0_tg_wanem_eth2 = 9000
        #
        # self.ol_tunnel_name = self.drive_data['overlay_tunnel_name']
        # self.ul_tunnel_name = self.drive_data['underlay_tunnel_name']
        # self.ha_tunnel_name_ecva = self.drive_data['ha_tunnel_name_ecva']
        # self.ha_tunnel_name_ecvb = self.drive_data['ha_tunnel_name_ecvb']
        # self.ha_tunnel_name_ecvb = self.drive_data['ha_tunnel_name_ecvb']
        #


        self.init()
        # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def configure_port_forwarding(self, nepk, port_configuration):

        if self.beyond819:
            postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % nepk, port_configuration)
        else:
            postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING % nepk, port_configuration)

        assert_true(self.verify_port_forwarding(nepk, port_configuration))

    def verify_port_forwarding(self, nepk, port_configuration):
        logging.info("Verify DMZ configuration.")
        for i in range(20):
            current_port_forwarding = getGmsRestSession(GmsRestURL.GMS_PORTFORWARDING % nepk)
            destSubnet = [x['destSubnet'] for x in current_port_forwarding]
            self.step.genInfo("Current portForwarding: %s, expected portForwarding: %s" % (current_port_forwarding, port_configuration))
            if len(port_configuration) == 0:
                if len(destSubnet) == 0:
                    self.step.genInfo("Pass: expected no portForwarding configured")
                    return True
            elif destSubnet[0] == port_configuration[0]['destSubnet']:
                self.step.genInfo("Pass: portForwarding configured")
                return True
            time.sleep(5)
        self.step.genInfo("Fail: portForwarding is not configured correctly")
        return False

    def addSecurityPolicy_GMS(self, sp, policy_data=None, prot="udp",src_zone="Default", dst_zone="Default", action="allow", acl="",
                          priority='10', logging="disable", logging_priority="0", rule='enable', match_json=None):
        '''
        This method is used for adding security policies between different zones of appliance
        author: Anil Rao
        '''
        self.step.genStep("Adding Security policy rule from zone %s to zone %s in %s" % (src_zone, dst_zone, sp['name']))
        app_id = self.getApplianceID(sp['name'])
        src_zone_id = self.get_zone_id_from_sp(sp, zone_name=src_zone)
        dst_zone_id = self.get_zone_id_from_sp(sp, zone_name=dst_zone)
        from_to = str(src_zone_id) + "_" + str(dst_zone_id)
        if match_json is None:
            match_json = {'acl': acl}
        if policy_data is None:
            # policy_data = {
            #     "data": {
            #         "map1": {
            #             from_to: {
            #                 "prio": {
            #                     priority: {
            #                         "match": match_json,
            #                         "misc": {'rule': rule, 'logging': logging, 'logging_priority': logging_priority},
            #                         "comment": "",
            #                         "gms_marked": False,
            #                         "set": {'action': action}
            #                     },
            #                     "65535": {
            #                         "match": {},
            #                         "misc": {'rule': 'enable', 'logging': 'disable', 'logging_priority': 0},
            #                         "comment": "",
            #                         "gms_marked": False,
            #                         "set": {'action': 'deny'}
            #                     }
            #                 }
            #             }
            #         }
            #     },
            #     "options": {
            #         "merge": False,
            #         "templateApply": False
            #     }
            # }
            #
            #
            policy_data = {
                         "data": {
                          "map1": {
                            from_to: {
                              "prio": {
                                priority: {
                                  "comment": "",
                                  "gms_marked": False,
                                  "match": {
                                    "acl": "",
                                    "src_ip": (lab_credentials.get('ip_1746') + "/24"),
                                    "dst_ip": (lab_credentials.get('ip_1758') + "/24"),
                                    "protocol": prot
                                  },
                                  "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
                                  },
                                  "set": {
                                    "action": "deny"
                                  }
                                },
                                "65535": {
                                  "comment": "",
                                  "gms_marked": False,
                                  "match": {
                                    "acl": ""
                                  },
                                  "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
                                  },
                                  "set": {
                                    "action": "allow"
                                  }
                                }
                              }
                            }
                          }
                        }
                        }

        mapsettings_data = {"map1": {"logging": {"imp_fw_drop": 2}}}
        postGmsRestSession(GmsRestURL.SECURITY_MAPS % app_id, policy_data)
        #postGmsRestSession(GmsRestURL.SECURITY_MAP_SETTINGS % app_id, mapsettings_data)
        time.sleep(20)  # waiting for security policy setting to get reflected in appliance
        self.step.genInfo("Security policy rule added from zone %s to zone %s" % (src_zone, dst_zone))

    def deleteSecurityPolicyMap(self, sp, map_name="map1"):
        self.step.genStep("Deleting Security policy map:  %s"%map_name)
        app_id = self.getApplianceID(sp['name'])
        deleteGmsRestSession(GmsRestURL.SECURITY_MAPS_DELETE % (app_id, map_name))
        mapsettings_data = {"map1": {"logging": {"imp_fw_drop": 2}}}
        postGmsRestSession(GmsRestURL.SECURITY_MAP_SETTINGS % app_id, mapsettings_data)
        time.sleep(20)  # waiting for security policy setting to get push to all appliances from orchestrator
        self.step.genInfo("Security policy map: %s deleted" % map_name)

    def sendIcmpTraffic(self, src_session, server_ip, ping_len="56", count='20'):
        self.result = ""
        self.tgs_all = [src_session]
        cmd_list6 = 'nohup ping ' + server_ip + ' -M do -s ' + ping_len + ' -c ' + count + ' > %s &'

        ping_hup_file = "/tmp/pingdump_TE1250.log"
        self.step.genInfo("\n\nDelete old ping log file \n\n")
        src_session.execute("rm -rf " + ping_hup_file)

        self.step.genInfo("\n\nStart ping traffic from tga client ---> tgb server \n\n")
        src_session.execute(cmd_list6 % ping_hup_file)

        time.sleep(int(count)+15)

        self.step.genInfo("\n\ncapture ping logs into file on both tga and print them \n\n")
        ping_client = src_session.execute("cat %s" % ping_hup_file)
        self.step.genInfo(ping_client)

        return ping_client

    def sendTraffic(self, prot):
        self.step.genInfo("\n\n Kill any stale iperf on wanem/source and tgb2/client")
        self.wanem_session.execute("killall iperf")
        self.tgb_server.execute("killall iperf")
        if prot == "udp":
            self.step.genInfo('nohup iperf -s -u -p %d &' % self.port)
            self.tgb_server.execute('nohup iperf -s -u -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -u -p %d -t 120 &' % (self.dst_ip, self.port))
            self.wanem_session.execute('nohup iperf -c %s -u -p %d -t 120 &' % (self.dst_ip, self.port))
        elif prot == "tcp":
            self.step.genInfo('nohup iperf -s -p %d &' % self.port)
            self.tgb_server.execute('nohup iperf -s -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -p %d -t 120 &' % (self.dst_ip, self.port))
            self.wanem_session.execute('nohup iperf -c %s -p %d -t 120 &' % (self.dst_ip, self.port))

        self.step.genStep("Sleep 130 seconds")
        time.sleep(130)

    def sendL2WTraffic(self, prot):
        self.step.genInfo("\n\n Kill any stale iperf on wanem/source and tgb2/client")
        self.wanem_session.execute("killall iperf")
        self.tgb_server.execute("killall iperf")
        if prot == "udp":
            self.step.genInfo('nohup iperf -s -u -p %d &' % self.port)
            self.tgb_server.execute('nohup iperf -s -u -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -u -p %d -t 120 &' % (self.dst_ip, self.port))
            self.wanem_session.execute('nohup iperf -c %s -u -p %d -t 120 &' % (self.dst_ip, self.port))
        elif prot == "tcp":
            self.step.genInfo(('nohup  iperf -s -B ' + lab_credentials.get('ip_1747')) + '%' + 'eth2 -p %d &' % self.port)
            self.wanem_session.execute(('nohup  iperf -s -B ' + lab_credentials.get('ip_1747')) + '%' + 'eth2 -p %d &' % self.port)
            #self.tgb_server.execute('nohup iperf -s -p %d &' % self.port)
            time.sleep(2)
            # self.step.genInfo('nohup iperf -c %s -B %s:8080 -p %d  -t 120 &' % (self.src_ip, self.dst_ip, self.port))
            self.tgb_server.execute(('nohup  iperf -c ' + lab_credentials.get('ip_1747') + ' -B ' + lab_credentials.get('ip_1760'))+'%'+'eth1 -p %s -t 120 &' % (self.port))
            self.tgb_server.execute(('nohup  iperf -c ' + lab_credentials.get('ip_1747') + ' -B ' + lab_credentials.get('ip_1760'))+'%'+'eth1 -p %s -t 120 &' % (self.port))
            #self.wanem_session.execute('nohup iperf -c %s -p %d -t 1000 &' % (self.dst_ip, self.port))

        self.step.genStep("Sleep 130 seconds")
        time.sleep(130)

    def openPortToListen(self, port=8080):
        self.step.genInfo(' ncat -k -l -p %s & '% port)
        self.tgb_server.execute(' ncat -k -l -p %s & ' % port)

    def closePortToListen(self):
        self.step.genInfo('killall ncat ')
        self.tgb_server.execute(' killall ncat')


    def verifyFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        for i in range(20):
            self.flows = self.fCli.getFlows(self.spsessions[1], ports=ports)['Flows']
            self.step.genInfo("---------Loop %s: %s." % (i + 1, self.flows))
            if len(self.flows) == 0:
                pass
            else:
                for flow in self.flows:
                    if sorted([flow['ip1'], flow['ip2']]) == sorted(ips) and prot == flow['protocol'] and tunnel == \
                            flow['tunnel']:
                        return True
            time.sleep(10)
        return False

    def verifyNoFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        found = False
        for i in range(20):
            found = False
            self.flows = self.fCli.getFlows(self.spsessions[1], ports=ports)['Flows']
            self.step.genInfo("---------Loop %s: %s." % (i + 1, self.flows))
            if len(self.flows) == 0:
                return True
            else:
                for flow in self.flows:
                    if sorted([flow['ip1'], flow['ip2']]) == sorted(ips) and prot == flow['protocol'] and tunnel == \
                            flow['tunnel']:
                        found = True
                        break
                if found:
                    pass
                else:
                    return True
            time.sleep(10)
        return False

    def verifySecurityPolicyDropCounter(self):
        self.step.genStep("Verify Security policy  drop is incrementing with cli 'tunbug l0'")
        self.harden_drop = [0, 0]
        ret1 = self.spsessions[1].execute('tunbug l0')
        drop1 = re.findall(r'Security policy drop \s+:.*?(\w+)', ret1, re.M)
        if drop1:
            self.harden_drop[0] = drop1[0]
            self.step.genStep("Security policy drop: %s" % drop1[0])
            return self.harden_drop[0]


    def tearDown(self):
        self.step.genInfo(" In temp tear down")
        # self.removeBIO()

