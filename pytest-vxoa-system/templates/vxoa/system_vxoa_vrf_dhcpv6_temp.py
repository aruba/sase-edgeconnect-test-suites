import lab_credentials
from api.common.apmgm_dependency import *
from pexpect.pxssh import pxssh, ExceptionPxssh
import session
import subprocess
import logging
import pdb
import UpgradeAppliance
import appliancehelper
from appliancehelper import CliHelper
from api.cli.configurationcli import *
logger = logging.getLogger(__name__)
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from templates.vxoa.system_vxoa_ospf_vrf_temp import SystemVxoaOspfVrf


class SystemVxoaVrfDHCPv6Temp(SystemVxoaOspfVrf,SystemVxoaTemp):
    """
    DHCPv6 Client on WAN interface and Other IPv6 methods
    Author: jkumar
    """

    def init(self):
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.step = StepGenerator(self.__class__.__doc__)
        self.gmsrest = GmsRest()
        #self.sps_name = ['keerthik-ecva','keerthik-ecvb']
        self.sps = ApMgmGlobals.getallAppliance()
        #self.sps = map(lambda x: ApMgmGlobals.getApplianceByIndex(x), self.sps_name)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.ipv6_address = ("2001:1111:1111:1111")
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_zones = self.drive_data['all_zones']
        self.all_segments = self.drive_data['all_segments']
        self.default_segment = self.all_segments[0]
        self.red_segment = self.all_segments[1]
        self.accept_zone = self.all_zones[0]
        self.deny_zone = self.all_zones[1]
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']
        self.beyond_9520 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0441')))


    def config_dhcpv6_on_appliance_wan1(self,fw_mode = None,sub_interface = False):
        self.step.genInfo("Enable DHCPv6 on ECVA wna1")
        app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(app1_deployment)
        app1_deployment["modeIfs"][2]["applianceIPs"][0]['wanNexthop'] = ('::')
        app1_deployment["modeIfs"][2]["applianceIPs"][0]['ip'] = ('::')
        app1_deployment["modeIfs"][2]["applianceIPs"][0]['dhcp'] = True
        app1_deployment["modeIfs"][2]["applianceIPs"][0]['version'] = 6
        if self.beyond_9520:
            app1_deployment["modeIfs"][2]["applianceIPs"][0]['intf_mode']="dhcpv6"
        if fw_mode != None:
            if fw_mode == "Statefull":
                app1_deployment["modeIfs"][2]["applianceIPs"][0]["harden"] = 2
            if fw_mode == "Statefull+SNAT":
                app1_deployment["modeIfs"][2]["applianceIPs"][0]["harden"] = 3
            if fw_mode == "Harden":
                app1_deployment["modeIfs"][2]["applianceIPs"][0]["harden"] = 1

        if sub_interface == True:
            sub_int = {
              "ip": ("::"),
              "mask": "",
              "wanNexthop": ("::"),
              "dhcp": True,
              "lanSide": False,
              "wanSide": True,
              "label": "",
              "harden": 0,
              "behindNAT": "none",
              "maxBW": {
                "outbound": 4000
              },
              "zone": 0,
              "comment": "",
              "vrf": 0,
              "version": 6,
              "vlan": "100"
            }
            app1_deployment["modeIfs"][2]["applianceIPs"].append(sub_int)
        self.step.genInfo(app1_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, app1_deployment, self.sps[0])
        time.sleep(60)

    def verfiy_dhcpv6_address(self,dhcpv6_address,intf_name=None):
        if intf_name==None:
            show_interface = self.spsessions[0].execute("show interfaces wan1 brief")
        else:
            show_interface = self.spsessions[0].execute("show interfaces %s brief" % intf_name)
        self.step.genInfo(re.findall(dhcpv6_address, show_interface))
        assert_true(re.search(dhcpv6_address, show_interface),"Ipv6 Address should be form subnet %s/64" % dhcpv6_address)


    def get_dhcpv6_address(self,sub_ipv6_address = None):
        self.step.genInfo("Get DHCPv6 on ECVA wna1")
        app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])

        if sub_ipv6_address == None:
            dhcpv6_address = app1_deployment["modeIfs"][2]["applianceIPs"][0]['ip']
            assert_true(self.ipv6_address in dhcpv6_address)
        else:
            dhcpv6_address = app1_deployment["modeIfs"][2]["applianceIPs"][1]['ip']
            assert_true(sub_ipv6_address in dhcpv6_address)
        return dhcpv6_address

    def remove_dhcpv6_config_from_wan1(self):
        self.step.genInfo("Remove DHCPv6 on ECVA wna1")
        appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app1_deployment, self.sps[0])
        time.sleep(60)


    def config_ipv4_on_lan_interfaces(self):
        self.step.genInfo("config ipv4 on lan interfaces of ECVA/B")
        app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(app1_deployment)
        app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        app1_deployment["modeIfs"][0]["applianceIPs"][0]['mask'] = 24
        app1_deployment["modeIfs"][0]["applianceIPs"][0]['ip'] = self.app_lan_ips[0]

        app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(app2_deployment)
        app2_deployment["modeIfs"][0]["applianceIPs"][0]['mask'] = 24
        app2_deployment["modeIfs"][0]["applianceIPs"][0]['ip'] = self.app_lan_ips[1]

        appliancePostBySp(RestURL.DEPLOYMENT, app1_deployment, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, app2_deployment, self.sps[1])
        time.sleep(80)

    def remove_ipv4_config_lan_intefaces(self):
        self.step.genInfo("remove ipv4 on lan interfaces of ECVA/B")
        appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app1_deployment, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app2_deployment, self.sps[1])
        time.sleep(120)

    def udp_traffic_to_ip(
            self,
            src_tgs_name=None,
            src_tg_ip=None,
            dest_ip=None):
        if (src_tg_ip is None) or (dest_ip is None):
            self.step.genStep("Provide Source TG IP and application_ip ")
        else:
            tgs_name = [src_tgs_name]
            tgs = createSpecificTgInfos(tgs_name, 'full')
            self.traffic_src_sess = tgs[0]['tgsess']
            self.step.genInfo(
                "Send UDP traffic, src: %s, dst: %s." %
                (src_tg_ip, dest_ip))
            self.traffic_src_sess.execute("killall ping")
            self.traffic_src_sess.execute("nohup iperf -c %s -p %s -u -t 900&" % (dest_ip,self.ports[1]))

    def configureSecpol(self, segment=None, zone=None, secmaps=None):
        if secmaps == None:
            vrf_zone_id = str(self.get_zone_id_vrf(segment, zone))
            zone_from_id_zone_to_id = vrf_zone_id + '_' + vrf_zone_id
            secmaps = {
            "data": {
              "map1": {
                zone_from_id_zone_to_id: {
                  "prio": {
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
                        "action": "deny"
                      }
                    }
                  }
                }
              }
            }
        }
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps, self.sps[0])
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps, self.sps[1])

    def get_flow(self,netpk=None,src=None,dst=None,protocol=None):
        try:
            self.url = "flow?nePk=" + netpk + "&&ip1=" + src + "&&&ip2=" + dst + "&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=last5m&bytes=total&duration=any&"
            logger.info(self.url)
            self.af1 = getGmsRestSession(self.url)
            logger.info(self.af1)
            if len(self.af1["flows"]) >= 1:
                for i in self.af1["flows"]:
                    if dst in i:
                        id = i[0]
                        seq = i[1]
                        #logger.info(id, seq)
                        return id, seq
                    else:
                        return False
            else:
                logger.info("Flow not found")
        except:
            self.step.genInfo("Provide the correct attributes")


    def verify_flow_reset(self,id=None,seq=None,netpk=None):
        self.getflowurl = "flow/flowDetails2?nePk=" + netpk + "&id=" + str(id) + "&seq=" + str(seq)
        flow_detail = getGmsRestSession(self.getflowurl)
        logger.info(flow_detail)
        assert_equal(flow_detail[0]["General"]["Stats"][14]["Active"], "No")

        self.flow_up_time = flow_detail[0]["General"]["Stats"][12]["Flow Up Time"]
        self.step.genInfo("denied flow up time %s" % self.flow_up_time)
        self.step.genInfo("wait for approx 64 sec and verify flow up time is not increased")
        time.sleep(10)
        flow_detail_1 = getGmsRestSession(self.getflowurl)
        self.step.genInfo("denied flow up time %s" % flow_detail_1[0]["General"]["Stats"][12]["Flow Up Time"])
        assert_equal(self.flow_up_time, flow_detail_1[0]["General"]["Stats"][12]["Flow Up Time"])


    def verify_inter_flow_denied(self,ipv4=None,src_ip =None,dst_ip=None):
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'tcp'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Deny'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
        ]

        # verfiy flow details
        self.step.genInfo("expected_flow_details -> %s" % expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip, port=self.ports[:1], sp=self.sps[0],
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'udp'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Deny'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
        ]

        # verfiy flow details
        self.step.genInfo("expected_flow_details -> %s" % expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip, port=self.ports[-1:], sp=self.sps[0],
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))

        if ipv4 == True:
            expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmp'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Deny'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
        ]
        else:
            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Protocol',
                 'value': 'icmpv6'
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Action',
                 'value': 'Deny'
                 },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
            ]

        # verfiy flow details
        self.step.genInfo("expected_flow_details -> %s" % expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip, port="0", sp=self.sps[0],
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))

    def verfiy_inter_zone_flow_accepted(self,ipv4=None,src_ip =None,dst_ip=None):
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'tcp'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
        ]

        # verfiy flow details
        self.step.genInfo("expected_flow_details -> %s" % expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip, port=self.ports[:1], sp=self.sps[0],
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'udp'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
        ]

        # verfiy flow details
        self.step.genInfo("expected_flow_details -> %s" % expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip, port=self.ports[-1:], sp=self.sps[0],
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))

        if ipv4 == True:
            expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmp'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
        ]
        else:
            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Protocol',
                 'value': 'icmpv6'
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Action',
                 'value': 'Allow'
                 },
                {'section': 'General',
                 'sub_section': 'Stats',
                 'flow_field': 'Active',
                 'value': 'Yes'
                 }
            ]

        # verfiy flow details
        self.step.genInfo("expected_flow_details -> %s" % expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip, port="0", sp=self.sps[0],
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))

    def config_to_allow_inter_zone_traffic(self, segment, src_zone, dst_zone):
        vrf_src_zone_id = str(self.get_zone_id_vrf(segment, src_zone))
        vrf_dst_zone_id = str(self.get_zone_id_vrf(segment, dst_zone))
        zone_from_id_zone_to_id_1 = vrf_src_zone_id + '_' + vrf_dst_zone_id
        zone_from_id_zone_to_id_2 = vrf_dst_zone_id + '_' + vrf_src_zone_id
        secmaps = {
            "data": {
                "map1": {
                    zone_from_id_zone_to_id_1: {
                        "prio": {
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
                    },
                    zone_from_id_zone_to_id_2: {
                        "prio": {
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
        self.configureSecpol(secmaps=secmaps)


    def sendallIPv6Traffic(self, ssh_key=None, src=None, dst=None, src_ip=None, dst_ip=None, translated_dst_ip=None, ping=True, ping_sp=False, tcp_ports=[], udp_ports=[], http=False, https=False, url=None, translated_tcp_ports=[], translated_udp_ports=[], tcp_traffic_duration=500, udp_traffic_duration=1000, src_type='tg', dst_type='tg', wanem_ip=None, internet_ip=None, ping_int=None, seg=None, use_only_seg=False, http_int=None):
        """
        Send icmp, tcp, udp traffic from src to dst
        author:jkumar

        """
        if src_type == dst_type == 'tg':
            tgs_name = [src, dst]
            tgs = createSpecificTgInfos(tgs_name, 'full', ssh_private_key=ssh_key)
            self.traffic_src_sess = tgs[0]['tgsess']
            self.traffic_dst_sess = tgs[1]['tgsess']
            if src_ip is None:
                src_ip = tgs[0]['datapath_ip']
            if dst_ip is None:
                dst_ip = tgs[1]['datapath_ip']
        else:
            wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
            if src_type == 'tg':
                tgs_name = [src]
                tgs = createSpecificTgInfos(tgs_name, 'full', ssh_private_key=ssh_key)
                self.traffic_src_sess = tgs[0]['tgsess']
                if src_ip is None:
                    src_ip = tgs[0]['datapath_ip']
            elif src_type == 'wanem':
                for wanem in wanems:
                    if src in wanem['name']:
                        self.traffic_src_sess = session.Wan_Emulator(wanem, ssh_private_key=ssh_key)
                        assert_true(wanem_ip is not None, 'wanem_ip can not be None if src_type is wanem')
                        src_ip = wanem_ip
                        break
            elif src_type == 'sp':
                self.traffic_src_sess = ApplianceSession(src, ssh_private_key=ssh_key)
            if dst_type == 'tg':
                tgs_name = [dst]
                tgs = createSpecificTgInfos(tgs_name, 'full', ssh_private_key=ssh_key)
                self.traffic_dst_sess = tgs[0]['tgsess']
                if translated_dst_ip is None:
                    if dst_ip is None:
                        dst_ip = tgs[0]['datapath_ip']
                else:
                    dst_ip = translated_dst_ip
            elif dst_type == 'wanem':
                for wanem in wanems:
                    if dst in wanem['name']:
                        self.traffic_dst_sess = session.Wan_Emulator(wanem, ssh_private_key=ssh_key)
                        assert_true(wanem_ip is not None, 'wanem_ip can not be None if dst_type is wanem')
                        if translated_dst_ip is None:
                            if dst_ip is None:
                                dst_ip = wanem_ip
                        else:
                            dst_ip = translated_dst_ip
                        break
            elif dst_type == 'internet':
                tcp_ports = []
                udp_ports = []
                if translated_dst_ip is None:
                    dst_ip = internet_ip
                else:
                    dst_ip = translated_dst_ip
            elif dst_type == 'sp':
                self.traffic_dst_sess = ApplianceSession(dst, ssh_private_key=ssh_key)
                applianceCliToShell(self.traffic_dst_sess)

        self.step.genStep("Sending Traffic, src: %s, dst: %s." % (src_ip, dst_ip))

        self.ping_output_file = "ping_result.txt"
        if ping:
            self.step.genInfo("Send ping traffic, src: %s, dst: %s." % (src_ip, dst_ip))
            if ping_int is None:
                self.traffic_src_sess.execute("nohup ping6 %s > %s &" % (dst_ip, self.ping_output_file))
            else:
                self.traffic_src_sess.execute("nohup ping6 -I %s %s > %s &" % (ping_int, dst_ip, self.ping_output_file))
        elif ping_sp:
            self.step.genInfo("Send ping6 traffic, src: %s, dst: %s." % (src_ip, dst_ip))
            if (ping_int is None) and (seg is None):
                applianceCliToShell(self.traffic_src_sess)
                self.traffic_src_sess.execute("nohup ping6 %s &" % dst_ip)
                applianceShellToCli(self.traffic_src_sess)
            elif seg is None:
                applianceCliToShell(self.traffic_src_sess)
                self.traffic_src_sess.execute("nohup ping6 -I %s %s &" % (ping_int, dst_ip))
                applianceShellToCli(self.traffic_src_sess)
            elif use_only_seg:
                self.traffic_src_sess.execute("ping6 %s -seg %s" % (dst_ip, seg))
            else:
                self.traffic_src_sess.execute("ping6 -I %s %s -seg %s" % (ping_int, dst_ip, seg))

        result={'result_udp':[],'result_tcp':[]}
        if udp_ports:
            for i in range(len(udp_ports)):
                t=int(time.time())
                r=['iperf_out_client_'+str(t), 'iperf_out_server_'+str(t)]
                port = udp_ports[i]
                if not translated_udp_ports:
                    self.step.genInfo("Send udpv6 traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                    self.traffic_dst_sess.execute("nohup iperf  --ipv6_domain -s -p {} -u  > {} 2>&1 &".format(port,r[1]))
                    self.step.genInfo("nohup iperf  --ipv6_domain -s -p {} -u  > {} 2>&1 &".format(port,r[1]))
                    time.sleep(1)
                    self.traffic_src_sess.execute("nohup iperf  --ipv6_domain -c %s -p %s -u -t %s > %s  2>&1 &" % (dst_ip, port, str(udp_traffic_duration),r[0]))
                    self.step.genInfo("nohup iperf  --ipv6_domain -c %s -p %s -u -t %s > %s  2>&1 &" % (dst_ip, port, str(udp_traffic_duration),r[0]))
                else:
                    translated_port = translated_udp_ports[i]
                    self.step.genInfo("Send udpv6 traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                    self.traffic_dst_sess.execute("nohup iperf  --ipv6_domain -s -p %s -u > %s 2>&1 &" % (translated_port,r[1]))
                    time.sleep(1)
                    self.traffic_src_sess.execute("nohup iperf  --ipv6_domain -c %s -p %s -u -t %s > %s 2>&1 &" % (dst_ip, port, str(udp_traffic_duration),r[0]))
                time.sleep(3)
                p=translated_port if translated_udp_ports else port
                result['result_udp'].append(self.validate_iperf_traffic(self.traffic_src_sess,self.traffic_dst_sess,src_ip,dst_ip,r,p,'udp'))

        if tcp_ports:
            for i in range(len(tcp_ports)):
                t=int(time.time())
                r=['iperf_out_client_'+str(t), 'iperf_out_server_'+str(t)]
                port = tcp_ports[i]
                if not translated_tcp_ports:
                    self.step.genInfo("Send tcpv6 traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                    self.traffic_dst_sess.execute("nohup iperf  --ipv6_domain -s -p %s > %s 2>&1 &" % (port,r[1]))
                    time.sleep(1)
                    self.traffic_src_sess.execute("nohup iperf  --ipv6_domain -c %s -p %s -t %s > %s 2>&1 &" % (dst_ip, port, str(tcp_traffic_duration),r[0]))
                else:
                    translated_port = translated_tcp_ports[i]
                    self.step.genInfo("Send tcpv6 traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                    self.traffic_dst_sess.execute("nohup iperf  --ipv6_domain -s -p %s > %s 2>&1 &" % (translated_port,r[1]))
                    time.sleep(1)
                    self.traffic_src_sess.execute("nohup iperf  --ipv6_domain -c %s -p %s -t %s > %s 2>&1 &" % (dst_ip, port, str(tcp_traffic_duration),r[0]))
                time.sleep(3)
                p=translated_port if translated_tcp_ports else port
                result['result_tcp'].append(self.validate_iperf_traffic(self.traffic_src_sess,self.traffic_dst_sess,src_ip,dst_ip,r,p))

        if tcp_ports or udp_ports:
            return result

        self.curl_output_file = "curl_output.txt"
        self.url = url
        if http:
            if http_int is None:
                self.traffic_src_sess.execute("nohup curl -v %s > %s &" % (url, self.curl_output_file))
            else:
                self.traffic_src_sess.execute("nohup curl -v --interface %s %s > %s &" % (http_int, url, self.curl_output_file))
        elif https:
            if http_int is None:
                self.traffic_src_sess.execute("nohup curl -v -k %s > %s &" % (url, self.curl_output_file))
            else:
                self.traffic_src_sess.execute("nohup curl -v -k --interface %s %s > %s &" % (http_int, url, self.curl_output_file))

    def abortv6Traffic(self, only_source=False):
        """
        Abort all traffic
        """
        self.step.genStep("Aborting traffic")
        if only_source:
            self.traffic_src_sess.execute("kill -9 `ps -ef | grep -e ping6 -e iperf | grep -v color | awk '{print $2}'`")
            self.traffic_src_sess.close()
        else:
            list([x.execute("kill -9 `ps -ef | grep -e ping6 -e iperf | grep -v color | awk '{print $2}'`") for x in [self.traffic_src_sess, self.traffic_dst_sess]])
            self.traffic_src_sess.close()
        self.step.genInfo("Traffic aborted")

    def configureSubInterfaceFromAppliancev6(self, sp=None,json_data=None, interface_name=None,vlan_ip=None,
                                             vlan_id = None,wanNexthop=None,zone_id = None,label = None, vrf_id=None):

        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                subInterface_data = {}
                subInterface_data["ip"] = vlan_ip
                subInterface_data["mask"] = 64
                subInterface_data["vlan"] = vlan_id
                subInterface_data["subif"] = None
                if interface_name.startswith("wan"):
                    subInterface_data["wanNexthop"] = wanNexthop
                else:
                    subInterface_data["wanNexthop"] = ""
                subInterface_data["wanSide"] = False if interface_name.startswith("lan") else True
                subInterface_data["lanSide"] = False if interface_name.startswith("wan") else True
                subInterface_data["dhcp"] = False
                subInterface_data["harden"] = 0
                subInterface_data["behindNAT"] = "none"
                subInterface_data["label"] = label
                if interface_name.startswith("wan"):
                    subInterface_data["maxBW"] = {"outbound": 4000}
                else:
                    subInterface_data["maxBW"] = {}
                subInterface_data["zone"] = int(zone_id) if zone_id else 0
                subInterface_data["vrf"] = int(vrf_id) if vrf_id else 0
                logger.info(subInterface_data)
                mIf["applianceIPs"].append(subInterface_data)
                self.step.genInfo(json_data)
                appliancePostBySp(RestURL.DEPLOYMENT, json_data,sp)

    def configVlanSubInterfaces(self):
        self.step.genStep("Create lan sub-interfaces with VLANs on Appliance A/B.")
        self.spsessions[0].execute((("system router rtr1 ip " + lab_credentials.get('ip6_0190') + " /64 nexthop 0.0.0.0 vlan 100")))
        self.spsessions[1].execute((("system router rtr1 ip " + lab_credentials.get('ip6_0196') + " /64 nexthop 0.0.0.0 vlan 200")))

    def addv6loopback(self, sp=None, interface=None, ip=None, mask=None, label="", zone=None,admin_status=True):
        loopback_data = {"admin": admin_status, "ipaddr": ip, "nmask": mask, "label": label, "zone": zone}
        appliancePostBySp(RestURL.LOOPBACK+"/"+interface, loopback_data, sp)

    def create_zones(self):
        next_id = getGmsRestSession(GmsRestURL.ZONES_NEXT_ID)['nextId']
        zone_id1 = str(next_id)
        zone_id2 = str(next_id + 1)
        zone_data = {
            zone_id1: {"name": "accept"},
            zone_id2: {"name": "deny"}}
        postGmsRestSession(GmsRestURL.ZONES, zone_data)
        time.sleep(120)

    def remove_zones(self):
        zone_data = {}
        postGmsRestSession(GmsRestURL.ZONES, zone_data)
        self.nextId_data = {
            "nextId": 1
        }
        postGmsRestSession(GmsRestURL.ZONES_NEXT_ID, self.nextId_data)
        time.sleep(120)
        
    def zones_eeenable(self):
        data = {"enable": True}
        postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, data)
        time.sleep(120)


