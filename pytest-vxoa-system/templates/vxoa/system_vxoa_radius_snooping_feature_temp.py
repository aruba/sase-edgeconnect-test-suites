import re
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import session
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp

class SystemVxoaRadiusSnoopingFeatureTemp(SystemVxoaTemp):
    """

    """

    def setUp(self):
        self.base_init()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.allocated_vlans = self.drive_data['allocated_vlans']
        self.wifi_names = self.drive_data['wifi_names']
        self.ports=self.drive_data['ports']
        self.appliances = self.drive_data['appliances']
        self.tgs = self.drive_data['tgs']
        self.tg_client1_route1 = self.drive_data['tg_client1_route1']
        self.tg_client1_route2 = self.drive_data['tg_client1_route2']
        self.tg_client2_route1 = self.drive_data['tg_client2_route1']
        self.tg_client2_route2 = self.drive_data['tg_client2_route2']
        self.wins = ApMgmGlobals.getTestbed().components(role='wincli')
        self.windows_sess = [WinSession(x) for x in self.wins]
        self.BIO=self.drive_data['BIO'][0]
        self.tg_client = self.windows_sess[0]
        self.tg_server = createSpecificTgInfos([self.tgs[2]], 'full')[0]
        self.tg_server['datapath_ip'] = self.tb_params['TGC1-ETH1']
        user1 = self.drive_data['user1']
        user2 = self.drive_data['user2']
        self.user1 = {'name': user1[0], 'mac': user1[1], "role": user1[2], "device": user1[3], "group": user1[4],
                      "vlan": user1[5]}
        self.user2 = {'name': user2[0], 'mac': user2[1], "role": user2[2], "device": user2[3], "group": user2[4],
                      "vlan": user2[5]}
        self.subint_interfaces = self.drive_data['subint_interfaces']
        self.subint_vlans = self.drive_data['subint_vlans']
        self.subint_ips = self.drive_data['subint_ips']
        self.dhcp_interfaces = self.drive_data['dhcp_interfaces']
        self.dhcp_appliance_ips = self.drive_data['dhcp_appliance_ips']
        self.dhcp_subnets = self.drive_data['dhcp_subnets']
        self.dhcp_start_ip_ranges = self.drive_data['dhcp_start_ip_ranges']
        self.dhcp_end_ip_ranges = self.drive_data['dhcp_end_ip_ranges']
        self.dhcp_gateway_ips = self.drive_data['dhcp_gateway_ips']
        self.dhcp_static_conf = self.drive_data['dhcp_static_conf']
        self.clearpass_host = self.drive_data['clearpass_host'][0]
        self.clearpass_base_url = "https://" + self.clearpass_host
        self.clearpass_client_id = self.drive_data['clearpass_client_id'][0]
        self.clearpass_client_secret = self.drive_data['clearpass_client_secret'][0]
        self.clearpass_username = self.drive_data['clearpass_username'][0]
        self.clearpass_password = self.drive_data['clearpass_password'][0]
        self.clearpass_token = ""
        self.clearpass_enf_pro_file = self.drive_data['clearpass_enforcement_profile_file'][0]
        self.clearpass_enf_pro_2_file = self.drive_data['clearpass_enforcement_profile_2_file'][0]
        self.clearpass_enf_pol_file = self.drive_data['clearpass_enforcement_policy_file'][0]
        self.clearpass_service_file = self.drive_data['clearpass_service_file'][0]


    def disconnect_wlan_on_windowsVM(self, win_sess):
        cmd = "netsh wlan disconnect"
        output = win_sess.execute(cmd)
        self.step.genInfo(output)


    def connect_wlan_on_windowsVM(self, win_sess, wifi_name, profile_path="",interface="" ):
        # Stopping remote desktop service, before executing 'netsh connect' command over ssh.
        # Due to some issue wifi connect doesn't works over ssh with remote desktop service enabled
        # self.step.genInfo("Stopping Remote Desktop service on windows VM")
        # cmd = "net stop termservice /y"
        # output = win_sess.execute(cmd)
        # self.step.genInfo(output)
        # time.sleep(30)
        self.step.genStep("Connect windows VM to wifi client")
        cmd = "netsh wlan connect %s" % wifi_name
        output = win_sess.execute(cmd)
        self.step.genInfo(output)
        success_msg = "Connection request was completed successfully"
        assert_true(success_msg in output, "Error: Failed to connect to Wi-Fi %s" % wifi_name)
        # self.step.genInfo("Starting Remote Desktop service on windows VM")
        # cmd = "net start termservice"
        # output = win_sess.execute(cmd)
        # self.step.genInfo(output)

    def get_overlay_id(self, overlay):
        #get overlay id
        self.oid = getGmsRestSession(GmsRestURL.OVERLAYS_CONFIG)
        oid = ""
        for i in self.oid:
            if i['name'] == overlay:
                oid = i['id']
                return oid
            else:
                continue
        if oid == None:
            return False

    def createBIO_withUserAttrs(self, user_role="", user_mac="", user_name="", user_device="", user_group="", user_vlan="", dst_user_role=""):
        match_criteria = ""
        if user_role:
            if match_criteria:
                match_criteria += ",\"either_up_role\":\"%s\"" % user_role
            else:
                match_criteria = "\"either_up_role\":\"%s\"" % user_role
        if user_mac:
            if match_criteria:
                match_criteria += ",\"src_up_mac\":\"%s\"" % user_mac
            else:
                match_criteria = "\"src_up_mac\":\"%s\"" % user_mac
        if user_name:
            if match_criteria:
                match_criteria += ",\"src_up_user\":\"%s\"" % user_name
            else:
                match_criteria = "\"src_up_user\":\"%s\"" % user_name
        if user_vlan:
            if match_criteria:
                match_criteria += ",\"src_up_vlan\":\"%s\"" % user_vlan
            else:
                match_criteria = "\"src_up_vlan\":\"%s\"" % user_vlan
        if user_group:
            if match_criteria:
                match_criteria += ",\"src_up_group\":\"%s\"" % user_group
            else:
                match_criteria = "\"src_up_group\":\"%s\"" % user_group
        if dst_user_role:
            if match_criteria:
                match_criteria += ",\"dst_up_role\":\"%s\"" % dst_user_role
            else:
                match_criteria = "\"dst_up_role\":\"%s\"" % dst_user_role

        BIOdetail = {
      "name": "Catchall",
      "match": {
        "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{%s,\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % match_criteria
      },
      "wanPorts": {"primary": ["1"], "backup": []},
      "bondingPolicy": 2,
      "boostTraffic": False,
      "overlayFallbackOption": "3",
      "internetPolicy": {"policyList": ["backhaul_via_overlay"]},
      "zoneId": 0
    }

        bio_id = self.get_overlay_id("Catchall")
        if bio_id:
            self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
            self.nepk2 = self.gmsrest.getAppliancesNepk(self.sps[2]['name'])
            self.gmsrest.removeApplyOverlay(nepk=self.nepk1, overlayid=bio_id)
            self.gmsrest.removeApplyOverlay(nepk=self.nepk2, overlayid=bio_id)
            self.gmsrest.delOverlays(id=bio_id)
        self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")

    def verifyTunnelsUpCount(self, sess, max_tun, loops=60, interval=15, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify expected number of tunnels are present and up/active.")
        for i in range(loops):
            sess.execute("no cli session paging enable")
            response = sess.execute("show tunnel summary")
            count2 = len(re. findall((r'Up -.*0.0.0.0'), response))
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

    def change_overlay_order(self):
        self.step.genInfo("change overlay order")
        bio_id = self.get_overlay_id(self.BIO)
        bio_id_default = self.get_overlay_id('Default')
        data = {
            "1": bio_id,
            "2": bio_id_default
        }
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_PRIORITY, data)


    def parse_radius_learned_cache(self, spsess):
        cache_dict = dict()
        cmd = "tunbug gu4"
        output = spsess.execute(cmd)
        lines = output.splitlines()
        keys_list = []
        for line in lines:
            if cmd in line or line == '':
                continue
            if not keys_list:
                keys_list = line.split('|')
            elif '--------' in line:
                continue
            else:
                vals = line.split('|')
                cache_dict[vals[0]] = dict()
                for i in range(0, len(keys_list)):
                    cache_dict[vals[0]][keys_list[i]] = vals[i]
        return cache_dict

    def startIperf3ServerOnLinux(self, tg, port):
        tgsess = tg['tgsess']
        cmd = "nohup iperf3 -s --port=%s &" % port
        self.step.genStep("Starting iperf3 server on tg %s with command %s" % (tg['name'], cmd))
        output = tgsess.execute(cmd)
        self.step.genInfo("iperf3 server started on tg %s" % tg['name'])


    def stopIperf3ServerOnLinux(self, tg):
        tgsess = tg['tgsess']
        cmd = "killall iperf3"
        self.step.genStep("Stopping iperf3 server on tg %s with command %s" % (tg['name'], cmd))
        output = tgsess.execute(cmd)
        self.step.genInfo("iperf3 server stopped on tg %s" % tg['name'])

    def sendTrafficFromLinux(self, tg, dst_ip, port, protocol="tcp", runtime="60"):
        tgsess = tg['tgsess']
        cmd = "nohup iperf3 -c %s --port %s -t %s &" % (dst_ip, port, runtime)
        if protocol == "udp":
            cmd = cmd + " --udp"
        self.step.genStep("Starting iperf3 %s traffic from Linux with command %s" % (protocol, cmd))
        tgsess.execute(cmd)
        return

    def stopTrafficFromLinux(self, tg):
        tgsess = tg['tgsess']
        self.step.genStep("Stopping iperf3 process on Linux")
        cmd = 'killall iperf3'
        output = tgsess.execute(cmd)

    def startIperf3ServerOnWindowsVM(self, winsess, port):
        cmd = "start /b C:\Automation\iperf3.exe -s --port=%s" % port
        self.step.genStep("Starting iperf3 server on windows VM with command %s" % cmd)
        output = winsess.execute(cmd)
        self.step.genInfo("iperf3 server started on Windows VM")

    def stopIperf3ServerOnWindowsVM(self, winsess):
        cmd = 'taskkill /IM iperf3.exe /F'
        self.step.genStep("Stopping iperf3 server on windows VM with command %s" % cmd)
        output = winsess.execute(cmd)
        if "SUCCESS" in output:
            self.step.genInfo("Process iperf3.exe stopped successfully on windows VM")
            return True
        self.step.genInfo("Process iperf3.exe isn't running or couldn't be stopped on windows VM")
        return False

    def sendTrafficFromWndowsVM(self, winsess, dst_ip, port, protocol="tcp", runtime="60"):
        cmd = "start /b C:\Automation\iperf3.exe -c %s --port %s --logfile C:\Automation\\traffic.log -t %s" % (dst_ip, port, runtime)
        if protocol == "udp":
            cmd = cmd + " --udp"
        self.step.genStep("Starting iperf3 %s traffic from windows VM with command %s" % (protocol, cmd))
        winsess.execute(cmd)
        return

    def stopTrafficFromWindowsVM(self, winsess):
        self.step.genStep("Stopping iperf3 process on windows VM")
        cmd = 'taskkill /IM iperf3.exe /F'
        output = winsess.execute(cmd)
        if "SUCCESS" in output:
            self.step.genInfo("Process iperf3.exe stopped successfully on windows VM")
            return True
        self.step.genInfo("Process iperf3.exe isn't running or couldn't be stopped on windows VM")
        return False

    def verify_user_details_in_cache(self, learned_cache, exp_vals=None):
        if not learned_cache:
            if exp_vals:
               assert_true(False, "Error: Learned Cache is empty, nothing to match with expected values")
            self.step.genInfo("As expected learned cache is empty. All Good as expected vals are empty as well")
            return
        if not exp_vals:
            assert_true(False, "Expected values were not provided for Matching")
            return
        self.step.genInfo("Learned Cache: %s" % learned_cache)
        self.step.genInfo("Expected Values: %s" % exp_vals)
        for key in exp_vals:
            if key == "User Device":
                self.step.genInfo("Skipping User device comparison, "
                                  "as for client occassionally it comes as NOFP in RADIUS packets")
                continue
            assert_true(learned_cache[exp_vals['User MAC']][key] == exp_vals[key],
                        "Error: Value mismatch in learned cache. "
                        "Expected: %s Actual: %s" % (exp_vals[key], learned_cache[exp_vals['User MAC']][key]))
        return

    def add_sub_interface(self,spa, iface, ip, vlan=None, mask=None, wanNexthop=None, zone=0, vrf=0, lanSide=False, update_dep={}):
        '''

        :param spa:
        :param iface: interface name as a string eg. "lan0"
        :param ip:
        :param vlan: string value
        :param mask: integer value
        :param update_dep:{
        zone:
        label:
        fwmode:
        }
        :return:

        Enhancement : Added to pass mask as value in argument
        Enhancement Author: Anil Rao (19th April 2021)
        '''
        self.step.genStep("Add sub interface")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                dep_ifaces["applianceIPs"].append(dep_ifaces["applianceIPs"][0].copy())
                logging.info("ip.............%s......%s"%(ip,dep_ifaces["applianceIPs"][-1]["ip"]))
                dep_ifaces["applianceIPs"][-1]["ip"] = ip
                if vlan:
                    dep_ifaces["applianceIPs"][-1]["vlan"] = vlan
                if mask is not None:
                    dep_ifaces["applianceIPs"][-1]["mask"] = mask
                if wanNexthop is not None:
                    dep_ifaces["applianceIPs"][-1]["wanNexthop"] = wanNexthop
                dep_ifaces["applianceIPs"][-1]["zone"] = zone
                dep_ifaces["applianceIPs"][-1]["vrf"] = vrf
                if lanSide:
                    dep_ifaces["applianceIPs"][-1]["lanSide"] = True
                logging.info("Deployment data to post %s"%dep_data)
                appliancePostBySp(RestURL.DEPLOYMENT,dep_data, spa)
                logging.info("Added sub iface %s with ip %s" % (iface,ip))
                if update_dep:
                    update_dep['phy_interface'] = iface
                    self.update_deployment_profile(spa, sub_int_update=True,sub_interfaces=[update_dep])
                    logging.info("Updated Deploymentfor sub iface %s with ip %s" % (iface, ip))
                break
        else:
            logging.warning("Unable to find the interface %s"%iface)

    def del_sub_interface(self,spa, iface, ip, vlan=None):
        '''

        :param spa:
        :param iface:
        :param ip:
        :param vlan:
        :return:
        '''
        self.step.genInfo("Delete sub interface")
        if vlan:
            vlan = int(vlan)
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        flag = False
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                for sub_iface in dep_ifaces["applianceIPs"]:
                    if sub_iface['ip'] == ip and sub_iface.get("vlan") == vlan:
                        dep_ifaces["applianceIPs"].pop(dep_ifaces["applianceIPs"].index(sub_iface))
                        logging.info("Going to delete the iface %s subinterface %s ip and vlan %s" % (iface,ip, str(vlan)))
                        logging.info("Deployment data to post %s" % dep_data)
                        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
                        flag = True
                        break
                else:
                    logging.warning("Unable to find the sub interface ip :%s and vlan %s" % (ip,str(vlan)))
        return flag

    def configure_dhcp_server(self, sp, intf, appliance_ip, subnet="", start_ip_range="", end_ip_range="", gateway_ip="", static_ip_assignment=None):
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        for dep_ifaces in dep_data["modeIfs"]:
            if intf == dep_ifaces["ifName"]:
                for applianceIP in dep_ifaces["applianceIPs"]:
                    if applianceIP["ip"] == appliance_ip:
                        if "dhcpd" not in applianceIP:
                            applianceIP["dhcpd"] = dict()
                            applianceIP["dhcpd"]["relay"] = dict()
                            applianceIP["dhcpd"]["server"] = dict()
                            applianceIP["dhcpd"]["server"] = {"prefix": "", "ipStart": "", "ipEnd": "", "gw": [],
                                                              "dns": [], "ntpd": [], "netbios": [],
                                                              "netbiosNodeType": "B", "maxLease": 172800,
                                                              "defaultLease": 86400, "ip_range": {}, "options": {},
                                                              "host": {}, "failover": False
                                                              }
                        applianceIP['dhcpd']['type'] = 'server'
                        if subnet:
                            applianceIP['dhcpd']['server']['prefix'] = subnet
                        if start_ip_range and end_ip_range:
                            applianceIP['dhcpd']['server']['ipStart'] = start_ip_range
                            applianceIP['dhcpd']['server']['ipEnd'] = end_ip_range
                        if gateway_ip:
                            applianceIP['dhcpd']['server']['gw'] = [gateway_ip]
                        if static_ip_assignment is not None:
                            applianceIP['dhcpd']['server']['host'] = {static_ip_assignment['host']:{}}
                            applianceIP['dhcpd']['server']['host'][static_ip_assignment['host']]['mac'] = static_ip_assignment['mac']
                            applianceIP['dhcpd']['server']['host'][static_ip_assignment['host']]['ip'] = static_ip_assignment['ip']

        logging.info("Deployment data to post %s" % dep_data)
        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, sp)

    def get_wlan_state(self, winsess):
        cmd = "netsh wlan show interface"
        output = winsess.execute(cmd)
        state = re.search(".*State\s+:\s+(\w+)", output).group(1)
        return state

    def verify_wlan_state(self, winsess, exp_state, loop=6, loop_wait=30):
        for i in range(loop):
            wlan_state = self.get_wlan_state(winsess)
            if wlan_state != exp_state:
                time.sleep(loop_wait)
                continue
            break
        assert_true(wlan_state == exp_state, "WLAN state expected %s actual %s" % (exp_state, wlan_state))

    def get_network_adapter_ip(self, winsess, adapter_name=""):
        cmd = "ipconfig /all"
        output = winsess.execute(cmd)
        lines = output.splitlines()

        found_adapter = False
        for i in range(len(lines)):
            if adapter_name in lines[i]:
                found_adapter = True
            if found_adapter and 'IPv4 Address' in lines[i]:
                self.step.genInfo("found adapter %s and IPv4 Address in line %s" % (adapter_name, lines[i]))
                if 'IPv4 Address' in lines[i+1]:
                    # This is being done to avoid scenarios where ipv4 address appears in 2 lines, where first one has
                    # incomplete ip address
                    # IPv4 Address. . . . . . . . . . . : <redacted-ip>
                    # IPv4 Address. . . . . . . . . . . : <redacted-ip>(Preferred)
                    continue
                match = re.search(r'\s*IPv4 Address.*?:\s*(\d+\.\d+\.\d+\.\d+)[^0-9]*', lines[i] + lines[i+1])
                if match:
                    ipaddr = match.group(1)
                    return ipaddr
                self.step.genInfo("1. ipaddress not found for adapter %s in output %s" % (adapter_name, output))
                return False
        self.step.genInfo("2. ipaddress not found for adapter %s in output %s" % (adapter_name, output))
        return False

    def confSecurityPolicy(self, sp, either_up_role="", src_up_mac="", src_up_user="", src_up_group="",
                           src_up_vlan="", dst_up_role="", rule_action="allow"):
        match = {}
        if either_up_role:
            match['either_up_role'] = either_up_role
        if src_up_mac:
            match['src_up_mac'] = src_up_mac
        if src_up_user:
            match['src_up_user'] = src_up_user
        if src_up_group:
            match['src_up_group'] = src_up_group
        if src_up_vlan:
            match['src_up_vlan'] = src_up_vlan
        if dst_up_role:
            match['dst_up_role'] = dst_up_role



        # policy_data = {"data": {"map1": {"0_0": {"prio": {"20000": {
        #     "match": match,
        #     "misc": {"rule": "enable", "logging": "disable", "logging_priority": 0}, "comment": "", "gms_marked": True,
        #     "set": {"action": rule_action}}, "65535": {"match": {}, "misc": {"rule": "enable", "logging": "disable",
        #                                                                  "logging_priority": 0}, "comment": "",
        #                                            "gms_marked": True, "set": {"action": default_rule_action}}}}}},
        #     "options": {"merge": False, "templateApply": False}}

        policy_data = {
    "data": {
        "map1": {
            "0_0": {
                "prio": {
                    "20": {
                        "match": match,
                        "misc": {
                            "rule": "enable",
                            "logging": "disable",
                            "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                            "action": rule_action
                        }
                    },
                    "65535": {
                        "match": {
                            "acl": ""
                        },
                        "misc": {
                            "rule": "enable",
                            "logging": "disable",
                            "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": True,
                        "set": {
                            "action": "allow"
                        }
                    }
                }
            }
        }
    },
    "options": {
        "merge": False,
        "templateApply": False,
        "allowUnknownDestRole": True
    }
}

        nepk = self.gmsrest.getAppliancesNepk(sp['name'])
        #postGmsRestSession(GmsRestURL.SECURITY_MAPS % nepk, policy_data)

        mapsettings_data = {"map1": {"logging": {"imp_fw_drop": 2}}}
        postGmsRestSession(GmsRestURL.SECURITY_MAPS % nepk, policy_data)
        postGmsRestSession(GmsRestURL.SECURITY_MAP_SETTINGS % nepk, mapsettings_data)
        #postGmsRestSession(GmsRestURL.SECURITY_MAP_SETTINGS % app_id, mapsettings_data)
        self.step.genInfo("Waiting for 60secs for security policies to sync to appliance.")
        time.sleep(60)  # waiting for security policy setting to get reflected in appliance
        self.step.genInfo("Security policy rule added from zone %s to zone %s" % ('default', 'default'))
        #self.addSecurityPolicy(sp, policy=policy_data)

    def restoreSecurityPolicy(self, sp, policy_data=""):
        if not policy_data:
            policy_data = {
                "data": {
                    "map1": {
                        "0_0": {
                            "prio": {
                                "65535": {
                                    "match": {
                                        "acl": ""
                                    },
                                    "misc": {
                                        "rule": "enable",
                                        "logging": "disable",
                                        "logging_priority": 0
                                    },
                                    "comment": "",
                                    "gms_marked": True,
                                    "set": {
                                        "action": "allow"
                                    }
                                }
                            }
                        }
                    }
                },
                "options": {
                    "merge": False,
                    "templateApply": False,
                    "allowUnknownDestRole": True
                }
            }

        nepk = self.gmsrest.getAppliancesNepk(sp['name'])
        mapsettings_data = {"map1": {"logging": {"imp_fw_drop": 2}}}
        postGmsRestSession(GmsRestURL.SECURITY_MAPS % nepk, policy_data)
        postGmsRestSession(GmsRestURL.SECURITY_MAP_SETTINGS % nepk, mapsettings_data)
        self.step.genInfo("Waiting for 60secs for security policies to sync to appliance.")
        time.sleep(60)  # waiting for security policy setting to get reflected in appliance
        self.step.genInfo("Security policy rule restored from zone %s to zone %s" % ('default', 'default'))

    def rebootAppliance(self, sps=None):
        if sps is None:
            sps = self.sps
        self.step.genStep("Reboot appliance")
        for sp in sps:
            self.spsession[sp['name']].execute('wr m')
            time.sleep(10)
            self.spsession[sp['name']].execute('reboot')
            time.sleep(5)
            self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([self.spsession[sps[0]['name']]])
        self.step.genStep("Wait 45 seconds to reboot ")
        time.sleep(45)
        self.step.genStep("Regain appliance session")
        for sp in sps:
            self.spsession[sp['name']].close()
        self.allspsessions = []
        self.spsession = {}
        self.sps = ApMgmGlobals.getallAppliance()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]

    def update_sub_int_vrf(self, sp, interface="", vlan=0, new_vrf=""):
        vrf_map = {}
        dep_profile = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        vrfs = applianceGetBySp(RestURL.VRF_SEGMENTS, sp)
        # sample output of above segments REST API
        # {
        #     "0": {
        #         "name": "Default"
        #     },
        #     "8": {
        #         "name": "red"
        #     },
        #     "9": {
        #         "name": "blue"
        #     }
        # }
        zones = applianceGetBySp(RestURL.ALL_ZONES, sp)
        # sample output of above zones REST API
        # {
        #     "15": {
        #         "name": "Default"
        #     },
        #     "16": {
        #         "name": "Unknown"
        #     },
        #     "17": {
        #         "name": "Default"
        #     },
        #     "18": {
        #         "name": "Unknown"
        #     }
        # }
        count_v = 0 # To count already iterated VRFs in above sample output
        for vrf in vrfs:
            name = vrfs[vrf]['name']
            vrf_map[name] = {}
            vrf_map[name]['id'] = vrf
            if name == "Default":
                vrf_map[name]['default_zone_id'] = "0"
            else:
                count_z = 1 # To count zones iterated in above zones sample output
                for zone in zones:
                    if zones[zone]['name'] == "Default":
                        if count_z == count_v: # We need to fetch relevant Default zone id from the zones rest output for VRF.
                            vrf_map[name]['default_zone_id'] = zone
                            break
                        count_z += 1

            count_v += 1

        dep_interfaces = dep_profile["modeIfs"]
        for intf in dep_interfaces:
            if intf['ifName'] != interface:
                continue
            appliance_ips = intf['applianceIPs']
            for app_ip in appliance_ips:
                if 'vlan' in app_ip:
                    if app_ip['vlan'] == vlan:
                        app_ip['vrf'] = int(vrf_map[new_vrf]['id'])
                        app_ip['zone'] = int(vrf_map[new_vrf]['default_zone_id'])
                        break
        appliancePostBySp(RestURL.DEPLOYMENT, dep_profile, sp)
        self.step.genInfo("Deployment profile updated for %s" % str(sp['name']))

    def add_route_vrf(self, sps=None, prefix=("0.0.0.0/0"), nexthop=("0.0.0.0"), interface="default", metric=50, dir="ANY",
                      vrf="Default"):
        self.step.genStep("Adding route for vrf %s" % vrf)
        if sps is None:
            sps = self.sps
        vrf_id = self.get_segment_id(segment=vrf)
        route_data = {
            "prefix": {
                prefix: {
                    "nhop": {
                        nexthop: {
                            "interface": {
                                interface: {
                                    "comment": "Automation",
                                    "metric": metric,
                                    "dir": dir,
                                    "gms_marked": False
                                }
                            }
                        }
                    }
                }
            }
        }
        tail_url = RestURL.VRF_SUBNETS3_CONFIGURED % str(vrf_id)
        list(map(lambda x: appliancePostBySp(tail_url, route_data, x), sps))
        self.step.genInfo("route added for vrf %s" % vrf)






    def tearDown(self):
        # Clear Radius learned Cache.
        cmd = "user-profile delete all"
        self.spsession[self.appliances[0]].execute(cmd)
        cmd = "user-profile radius-snooping enable"
        self.spsession[self.appliances[0]].execute(cmd)
        bio_id = self.get_overlay_id(self.BIO)
        if bio_id:
            self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
            self.nepk2 = self.gmsrest.getAppliancesNepk(self.sps[2]['name'])
            self.gmsrest.removeApplyOverlay(nepk=self.nepk1, overlayid=bio_id)
            self.gmsrest.removeApplyOverlay(nepk=self.nepk2, overlayid=bio_id)
            self.gmsrest.delOverlays(id=bio_id)
        self.stopTrafficFromWindowsVM(self.windows_sess[0])
        self.stopTrafficFromWindowsVM(self.windows_sess[1])
        self.stopTrafficFromLinux(self.tg_server)
        for winsess in self.windows_sess:
            cmd = "route delete %s" % self.tg_client1_route1[0]
            winsess.execute(cmd)
            self.disconnect_wlan_on_windowsVM(winsess)
        self.restoreSecurityPolicy(self.sps[0])









