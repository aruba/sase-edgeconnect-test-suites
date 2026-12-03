import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re
import time
from retry import retry
import ipaddress


class SystemVxoaDhcpRelayPerVrfTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    DHCP relay per VRF temp file
    author: sselvarajan
    """

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.gmsrest = GmsRest()
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.tg_names = self.get_tgs(self.tb_components)
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.segments = self.drive_data["all_segments"]
        self.label_ids = self.wan_labels.values()
        self.tg_ses = []
        for tg in self.tgs_info:
            self.tg_ses.append(tg['tgsess'])
        self.wanem_sess = createWanemCliSession(0)
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp_names = [x['name'] for x in self.sps]
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("Appliances: {}".format(self.appliances))
        self.nepk_list = self.getAllApplianceID(self.sps)
        self.step.genInfo("Completed Initial setup")
        self.beyond9010 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.beyond9030 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0390')))
        self.beyond9500 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0439')))
        self.master = compareApplianceVersion(self.spsessions[0], (('0.0.0.0')))
        self.gms_beyond_9040 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.0.4')
        self.acl_name = "test_dhcp_relay"
        self.acl_config = [
            [10, 'any', 'permit']
        ]
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False
        self.sp0_wan0_ip = self.getIntfIP(sess=self.spsessions[0], intf="wan0", cli_type='spcli')
        self.sp0_wan1_ip = self.getIntfIP(sess=self.spsessions[0], intf="wan1", cli_type='spcli')
        self.sp0_lan0_ip = self.getIntfIP(sess=self.spsessions[0], intf="lan0", cli_type='spcli')
        self.sp0_lan1_ip = self.getIntfIP(sess=self.spsessions[0], intf="lan1", cli_type='spcli')
        self.sp1_lan0_ip = self.getIntfIP(sess=self.spsessions[1], intf="lan0", cli_type='spcli')
        self.sp1_lan1_ip = self.getIntfIP(sess=self.spsessions[1], intf="lan1", cli_type='spcli')
        self.sp1_wan0_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan0", cli_type='spcli')
        self.sp1_wan1_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan1", cli_type='spcli')
        self.wanem_to_sp0 = self.getIntfIP(sess=self.wanem_sess, intf="eth1", cli_type='tgcli')
        self.wanem_to_sp1 = self.getIntfIP(sess=self.wanem_sess, intf="eth2", cli_type='tgcli')
        self.tga_eth1 = self.getIntfIP(sess=self.tg_ses[0], intf="eth1", cli_type='tgcli')
        self.tga_eth2 = self.getIntfIP(sess=self.tg_ses[0], intf="eth2", cli_type='tgcli')
        self.tgb_eth1 = self.getIntfIP(sess=self.tg_ses[1], intf="eth1", cli_type='tgcli')
        self.tgb2_eth1 = self.getIntfIP(sess=self.tg_ses[2], intf="eth1", cli_type='tgcli')
        self.dhcp_client = self.tgs_info[0]
        self.dhcp_servers = [self.tgs_info[1], self.tgs_info[2]]
        self.mg_subnet = "%s0.0" % re.findall(r'\d+\.\d+\.', self.wanem_to_sp0)[0]
        self.step.genInfo("Template file setup completed!")
        self.init()# Testcase specific init will override this

    def getIntfIP(self,sess,intf,cli_type='spcli'):
        self.step.genInfo("Get %s interface IP"%intf)
        if cli_type=="spcli":
            intf_detail= sess.execute('show interface %s brief'%intf)
            intf_ip = re.search('[IP | IPv4] address:\s+(\d+.\d+.\d+.\d+)',intf_detail).group(1)
        else:
            intf_detail = sess.execute('ifconfig %s' % intf)
            intf_ip = re.search('inet\s+(\d+.\d+.\d+.\d+)\s+netmask',intf_detail).group(1)
        return intf_ip

    def get_tgs(self, tb_data):
        """
        To get the TGs present in the testbed json
        """
        tgs = []
        for dev in tb_data.keys():
            if tb_data[dev]['role'] == "tgcli":
                tgs.append(tb_data[dev]['name'])
        return tgs

    def getAllApplianceID(self, sps):

        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for sp in sps:
            mgmt_ip = sp['mgmt_addr']
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        nepk_list = ids
        self.step.genInfo("Appliance Nepk ids are {}.".format(nepk_list))
        return nepk_list


    def cleanup_overlays(self):
        self.step.genStep('Configure Interface labels from GMS and push labels to appliances')
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.gmsrest.pushLabels()

    def enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def delTunnelGroup(self):
        if self.gms_beyond_9040 or self.beyond9030:
            self.step.genInfo('Tunnel group not supported in the current appliance/GMS version hence skipping '
                              'this step')
        else:
            tunnelGroup = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
            for intf in tunnelGroup:
                groupsId = intf['id']
                deleteGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ID % groupsId)

    def cancelBuildtunnel(self, tunnelGroMan="false"):
        """
        Alarm:Both Overlay Manager and Tunnel Group manager are ENABLED. You can enable one or the other. Turn off tunnel groups manager
        :return:
        """
        if self.gms_beyond_9040 or self.beyond9030:
            self.step.genInfo(
                'Tunnel group not supported in the current appliance/GMS version hence skipping this step')
        else:
            data = {
                "enable": tunnelGroMan
            }
            postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_PROPERTIES, data)

    def configOverlay(self):
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        deleteTunnel(self.spsessions)
        self.delTunnelGroup()
        self.cancelBuildtunnel()
        data = {"name": "test_relay", "match": {"acl": self.acl_name},
                "useBackupOnBrownout": False,
                "overlayFallbackOption": 1,
                "bondingPolicy": 1,
                "wanPorts": {"primary": [str(self.wan_labels[self.drive_data['dep_labels'][0]])],
                             "backup": [],
                             },
                "internetPolicy": {}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=4))
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep(
            "Verify tunnels are applied by overlay.")
        spsession = [self.spsessions[0], self.spsessions[1]]
        self.verifyTunnelsUpCount(spsession, max_tun=1)

    def setupDHCPServer(self, sess, multi_subnets=False, **kwargs):
        ip_addr1 = kwargs.get("ip_addr1")
        ip_addr2 = kwargs.get("ip_addr2")
        router = kwargs.get("router")
        start_ip = kwargs.get("start_ip", 11)
        end_ip = kwargs.get("end_ip", 254)
        intf_data = sess.execute("ip addr show eth1")
        pattern = "inet (\d+\.\d+\.\d+\.\d+\/\d.)"
        local_ip = re.search(pattern, intf_data).group(1)
        network = ipaddress.ip_network(local_ip, strict=False)
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=start_ip, endIp=end_ip, dns=(lab_credentials.get('ip_0385')),
                                                            ntp=(lab_credentials.get('ip_0527')))
        if multi_subnets:
            prefix1 = re.findall(r'.*\.', ip_addr1)[0]
            subnet1 = '%s0' % prefix1
            range1_from = prefix1+str(start_ip)
            range1_to = prefix1+str(end_ip)
            broadcast_address1 = '%s255' % prefix1
            router1 = '%s' % router[0]
            prefix2 = re.findall(r'.*\.', ip_addr2)[0]
            subnet2 = '%s0' % prefix2
            range2_from = prefix2+str(start_ip)
            range2_to = prefix2+str(end_ip)
            broadcast_address2 = '%s255' % prefix2
            router2 = '%s' % router[1]
            configure_content = (
                    "ddns-update-style interim;\n"
                    "ignore client-updates;\n"
                    "subnet %s netmask %s {\n"
                    "range %s %s;\n"
                    "option subnet-mask %s;\n"
                    "option broadcast-address %s;\n"
                    "option routers %s;\n"
                    "option domain-name-servers %s;\n"
                    "option ntp-servers %s;\n"
                    "default-lease-time %s;\n"
                    "max-lease-time %s;\n"
                    "}\n"
                    "subnet %s netmask %s {\n"
                    "range %s %s;\n"
                    "option subnet-mask %s;\n"
                    "option broadcast-address %s;\n"
                    "option routers %s;\n"
                    "option domain-name-servers %s;\n"
                    "option ntp-servers %s;\n"
                    "default-lease-time %s;\n"
                    "max-lease-time %s;\n"
                    "}\n"
                    "subnet %s netmask %s {\n"
                    "}\n"
                    % (
                        subnet1, dhcpConfiguration['dhcp_netmask'],
                        range1_from, range1_to, dhcpConfiguration['dhcp_subnet_mask'],
                        broadcast_address1, router1,
                        dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                        dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],

                        subnet2, dhcpConfiguration['dhcp_netmask'],
                        range2_from, range2_to, dhcpConfiguration['dhcp_subnet_mask'],
                        broadcast_address2, router2,
                        dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                        dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],
                        str(network.network_address), str(network.netmask))
            )
        else:
            prefix1 = re.findall(r'.*\.', ip_addr1)[0]
            subnet1 = '%s0' % prefix1
            range1_from = prefix1+str(start_ip)
            range1_to = prefix1+str(end_ip)
            broadcast_address1 = '%s255' % prefix1
            router1 = '%s' % router[0]
            configure_content = (
                "ddns-update-style interim;\n"
                "ignore client-updates;\n"
                "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
                "}\n"
                "subnet %s netmask %s {\n"
                "}\n"
                % (
                    subnet1, dhcpConfiguration['dhcp_netmask'],
                    range1_from, range1_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address1, router1,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],
                    str(network.network_address), str(network.netmask))
            )
        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        self.step.genInfo("DHCP Config: {}".format(configure_content))
        sess.execute("service dhcpd start")
        sess.execute("service dhcpd status")

    def stopDHCPServer(self, sess):
        self.step.genStep("Stop dhcp service.")
        sess.execute("mv -f /etc/dhcp/dhcpd.conf.bak /etc/dhcp/dhcpd.conf")
        sess.execute("service dhcpd stop")
        sess.execute("echo '' > /var/lib/dhcpd/dhcpd.leases")

    def setupDHCPRelay(self, json_data, interface, appliance, **kwargs):
        policy = kwargs.get("policy", "append")
        enabled = kwargs.get("enabled", True)
        per_segment = kwargs.get("per_segment", False)
        orchestrator = kwargs.get("orchestrator", False)
        nepk = kwargs.get("nepk")
        conf_change = kwargs.get("conf_change", True)
        self.step.genInfo("Configure DHCP Relay on {}".format(interface))
        if per_segment:
            json_data["sysConfig"]["serverPerSegment"] = True
        else:
            json_data["sysConfig"]["serverPerSegment"] = False
        if conf_change:
            for data in json_data["modeIfs"]:
                if data["ifName"] in interface.keys():
                    val = json_data["modeIfs"].index(data)
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["type"] = 'relay'
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = [interface[data["ifName"]]]
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = enabled
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = policy
                    if self.beyond9500 or self.master:
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt1"] = True
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt5"] = True
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt10"] = True
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt11"] = True
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt150"] = False
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt151"] = True
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt152"] = True
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = (("0.0.0.0/0"))
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = (("0.0.0.0"))
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = (("0.0.0.0"))
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][0] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["failover"] = False
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["options"] = {}

        self.step.genInfo(json_data)
        if orchestrator:
            self.step.genStep("Configuring DHCP relay through orchestrator.")
            ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, json_data)
            self.step.genInfo(ret)
        else:
            self.step.genStep("Configuring DHCP relay from appliance.")
            validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, appliance)
            self.step.genInfo("%s" % validate)
            assert_true(not validate['err'])
            self.step.genInfo(json_data)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, appliance)
            self.step.genInfo(ret)

    @retry(Exception, delay=15, tries=10)
    def verify_dhcp_assignment(self, tg, mac, interface, server_ip, relay_ip):
        """
        Send DHCP client req using dhtest and verify
        """
        tg['tgsess'].execute('clear')
        tg['tgsess'].execute('cd /root/dhtest-master/')
        response = tg['tgsess'].execute("./dhtest -m {} -i {} -T 5 -V".format(mac, interface))
        tg['tgsess'].execute('killall dhtest')
        if "DHCP offer received" not in response:
            raise Exception("DHCP offer not received.")
        if "DHCP server  - {}".format(str(server_ip)) not in response:
            raise Exception("DHCP server -{} is not found in response".format(server_ip))
        if "DHCP Relay agent IP - {}".format(relay_ip) not in response:
            raise Exception("DHCP Relay agent IP - {} is not found in the response".format(relay_ip))
        received_ip = re.search("DHCP offered IP from server - (\d+\.\d+\.\d+\.\d+)", response).group(1)
        return received_ip

    def Update_vrf_deployment(self, session, interface, vrf, vrf_zone_id=None):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id == None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id = vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id = vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"] == interface:
                logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"] = vrf
                    j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)
        time.sleep(5)

    def verifyFlow(self, src_ip, dst_ip, port1, port2, sp, appExp=''):
        try:
            detailInfo1 = self.getFlowDetailRest(src_ip, dst_ip, port1, port2, sp)
            if (appExp != ''):
                appCurr = detailInfo1["General"]["Route"]["Application"]
                self.step.genInfo('General-Route-Application: %s' % detailInfo1["General"]["Route"]["Application"])
                if (appExp in appCurr):
                    return True
        except Exception as e:
            if self.flow_flag == 10:
                raise AssertionError(e)
            else:
                self.flow_flag += 1
                time.sleep(10)
                self.verifyFlow(src_ip, dst_ip, port1, port2, sp, appExp)

    @retry(Exception, delay=15, tries=5)
    def verifyDHCPStatusOnServer(self, sess, clients):
        self.step.genStep("Verify DHCP status on server for {}".format(clients))
        dhcp_message = sess.execute("grep -r 'DHCPDISCOVER from' /var/log/messages -1 | tail -2")
        self.step.genInfo(dhcp_message)
        if "DHCPOFFER on %s to %s" % (clients[1], clients[0]) not in dhcp_message:
            dhcp_message2 = sess.execute("grep -r 'DHCPOFFER on {} to {}' /var/log/messages -1".
                                         format(clients[1], clients[0]))
            if "DHCPOFFER on %s to %s" % (clients[1], clients[0]) not in dhcp_message2:
                raise Exception("Verification in DHCP server failed.")


    def verifyDHCPRelayConfigInAppliance(self, sp):
        self.step.genStep("Verify that DHCP Relay is enabled on the appliance successfully")
        applianceCliToShell(sp)
        time.sleep(10)
        response = sp.execute("ps -ef | grep dhcrelay")
        self.step.genInfo(response)
        applianceShellToCli(sp)

    def getFlowDetailRest(self, src_ip, dst_ip, port1, port2, sp):
        self.step.genStep(
            "Get flow details(src: %s, dst: %s, port1: %s, port2:%s)." % (src_ip, dst_ip, port1, port2))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo("Flows:%s" % flows)
        flow = \
            [x for x in flows if
             sorted([port1, port2]) == sorted([x[10], x[17]]) and sorted([src_ip, dst_ip]) == sorted(
                 [x[9], x[16]])][0]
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
        return details

    def stopDHCPServer(self, sessions):
        for sess in sessions:
            self.step.genStep("Stop dhcp service.")
            sess.execute("mv -f /etc/dhcp/dhcpd.conf.bak /etc/dhcp/dhcpd.conf")
            sess.execute("service dhcpd stop")
            sess.execute("echo '' > /var/lib/dhcpd/dhcpd.leases")

    def configure_sub_interface(self, nepk, interface, ip, count, vlan_id_start, **kwargs):
        dhcp_relay = kwargs.get("relay", False)
        dhcp_server = kwargs.get("server", "")
        option82 = kwargs.get("options82", True)
        vrf = kwargs.get("vrf", False)
        dep_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk)
        new_interfaces = []
        vlans = []
        for data in dep_data["modeIfs"]:
            if data["ifName"] == interface:
                val = dep_data["modeIfs"].index(data)
                for i in range(vlan_id_start, vlan_id_start + count):
                    new_ip = ip.replace(re.split("\.", ip)[1], str(i))
                    vlan = str(i)
                    data = {
                        "ip": new_ip,
                        "mask": "24",
                        "vlan": vlan,
                        "subif": None,
                        "wanNexthop": "",
                        "wanSide": False if interface.startswith("lan") else True,
                        "lanSide": False if interface.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {},
                        "zone": 0,
                        "comment": "",
                        "version": 4,
                        "vrf": 0,
                        "proxy_arp": False
                        }
                    if dhcp_relay:
                        dhcp_data = {"dhcpd": {
                            "type": "relay",
                            "server": {
                                "prefix": (("0.0.0.0/0")),
                                "ipStart": (("0.0.0.0")),
                                "ipEnd": (("0.0.0.0")),
                                "gw": [],
                                "dns": [],
                                "ntpd": [],
                                "netbios": [],
                                "netbiosNodeType": "B",
                                "maxLease": 0,
                                "defaultLease": 0,
                                "ip_range": {},
                                "options": {},
                                "host": {},
                                "failover": False
                            },
                            "relay": {
                                "dhcpserver": [dhcp_server],
                                "option82": option82,
                                "option82_policy": "append"
                            }
                        }}
                        data.update(dhcp_data)
                    if vrf:
                        data["vrf"] = self.get_segment_id(segment=self.segments[count])
                    dep_data["modeIfs"][val]["applianceIPs"].append(data)
                    new_interfaces.append(interface+"."+vlan)
                    vlans.append(vlan)
        self.step.genInfo("Adding SubInterfaces Dep data: \n {}".format(dep_data))
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, dep_data)
        return new_interfaces, vlans

    def ConfigVlanOnTG(self, tg, interface_name, num, start):
        for vlan in range(start, start + num):
            self.step.genInfo("Add vlan: %s.%d" %(interface_name, vlan))
            tg.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, vlan, vlan))
            tg.execute("ip link set dev %s.%d up" % (interface_name, vlan))

    def remove_vlan_in_tg(self, tg, interface_name, num, start):
        for vlan in range(start, start + num):
            self.step.genInfo("Delete vlan: %s.%d" %(interface_name, vlan))
            tg.execute("ip link del %s.%d" % (interface_name, vlan))

    def Update_sub_interface_vrf_deployment(self, session, interface, vrf, vlan, vrf_zone_id=None):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        for i in json_data["modeIfs"]:
            if i["ifName"] == interface:
                for j in i["applianceIPs"][1::]:
                    if str(j["vlan"]) in vlan:
                        j["vrf"] = vrf[list(i["applianceIPs"][1::]).index(j)]
                        if vrf_zone_id == None:
                            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
                            zone_id = vrf_zone[str(vrf[list(i["applianceIPs"][1::]).index(j)])]["0"]["id"]
                        else:
                            zone_id = vrf_zone_id
                        j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)
        time.sleep(5)

    def setupDHCPRelayWithSubOptions(self, json_data, interface, appliance, **kwargs):
        '''
            Here json data means json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
            per_segment = False (Common DHCP server for all segments) will be selected
            per_segment = True (Distinct DHCP server per segment) will be selected

            interface Data format
            interface={"lan0": self.dhcpserverip, "lan1": self.dhcpserverip_2}
        '''
        policy = kwargs.get("policy", "append")
        per_segment = kwargs.get("per_segment", False)
        option82 = kwargs.get("enabled", True)
        suboption1 = kwargs.get("suboption1", False)
        suboption5 = kwargs.get("suboption5", False)
        suboption10 = kwargs.get("suboption10", False)
        suboption11 = kwargs.get("suboption11", False)
        suboption150 = kwargs.get("suboption150", False)
        suboption151 = kwargs.get("suboption151", False)
        suboption152 = kwargs.get("suboption152", False)
        orchestrator = kwargs.get("orchestrator", False)
        nepk = kwargs.get("nepk")
        conf_change = kwargs.get("conf_change", True)
        vlan = kwargs.get("vlan", False)
        self.step.genInfo("Configure DHCP Relay on {}".format(interface))
        if per_segment:
            json_data["sysConfig"]["serverPerSegment"] = True
        else:
            json_data["sysConfig"]["serverPerSegment"] = False
        if conf_change:
            for data in json_data["modeIfs"]:
                if data["ifName"] in interface.keys():
                    val = json_data["modeIfs"].index(data)
                    key_value=0
                    if vlan:
                        key_value=1
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["type"] = 'relay'
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"]["dhcpserver"] = [interface[data["ifName"]]]
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"]["option82"] = option82
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"]["option82_policy"] = policy
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"]["opt82SubOpt1"] = suboption1
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"]["opt82SubOpt5"] = suboption5
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"]["opt82SubOpt10"] = suboption10
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"]["opt82SubOpt11"] = suboption11
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"]["opt82SubOpt150"] = suboption150
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"]["opt82SubOpt151"] = suboption151
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["relay"]["opt82SubOpt152"] = suboption152
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["gw"] = []
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["prefix"] = (("0.0.0.0/0"))
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["ipStart"] = (("0.0.0.0"))
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["ipEnd"] = (("0.0.0.0"))
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["ip_range"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["ip_range"][0] = {}
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["ntpd"] = []
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["netbios"] = []
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["netbiosNodeType"] = "B"
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["dns"] = []
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["dns"] = []
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["failover"] = False
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["host"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][key_value]["dhcpd"]["server"]["options"] = {}

        self.step.genInfo(json_data)
        if orchestrator:
            self.step.genStep("Configuring DHCP relay through orchestrator.")
            ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, json_data)
            self.step.genInfo(ret)
        else:
            self.step.genStep("Configuring DHCP relay from appliance.")
            validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, appliance)
            self.step.genInfo("%s" % validate)
            assert_true(not validate['err'])
            self.step.genInfo(json_data)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, appliance)
            self.step.genInfo(ret)

    def ChangeInterfaceMgmtService(self,sps,interface):
        if len(sps) != 0:
            mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES,sps)
            mgmt_json_data['dhcrelay']['srcinf'] = interface
            time.sleep(10)
            ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data,sps)
            self.step.genInfo(ret)

    def RemoveDHCPRealyConfig(self,interface,sps):
        '''
        interface : the interface on which the config to be removed
        sps : appliance details
        '''
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for i in json_data['modeIfs']:
            if i['ifName'] == interface:
                if 'dhcpd' in i['applianceIPs'][0] : i['applianceIPs'][0].pop('dhcpd')
                if 'ra' in i['applianceIPs'][0] : i['applianceIPs'][0].pop('ra')
        appliancePostBySp(RestURL.DEPLOYMENT, json_data,sps)


    def GetTcpdumpData(self,app_sess=None,tg_sess=None,filename='dhcp.txt',suboption11=False,interface_name="eth1",dhcp_relay_ip=None):
        if app_sess is None:
            return "Error : No appliance session Available"
        if tg_sess is None:
            return "Error : No Tg session Available"
        self.step.genStep("Get tcpdump data on appliance")
        applianceCliToShell(app_sess)
        app_sess.execute(f"rm -rf {filename}")
        app_sess.execute(f"timeout 60 tcpdump -i lan0 port 67 -v > {filename} &")
        self.step.genStep("Send DHCP request from the Tg")
        dhcp_data=tg_sess.execute(f'timeout 120 dhclient -d {interface_name}')
        self.step.genInfo(f"DHCP Request Data : {dhcp_data}")
        self.VerifyDHCPRenewal(dhcp_data,suboption11,dhcp_relay_ip)
        time.sleep(10)
        self.step.genStep("Get collected tcpdump data")
        tcp_dump_data = self.ecvb_session.execute(f"cat {filename}")
        self.step.genInfo(f"Received tcpdump data : {tcp_dump_data}")
        app_sess.execute(f"rm -rf {filename}")

        dhcp_release_data=tg_sess.execute(f'timeout 15 dhclient -d {interface_name} -r')
        self.step.genInfo(f"DHCP Relase Data : {dhcp_release_data}")
        applianceShellToCli(app_sess)
        return tcp_dump_data

    def VerifySubOption(self,suboption1=False,suboption5=False,suboption10=False,suboption11=False,suboption150=False,suboption151=False,suboption152=False,tcpdump_data=None):
        self.step.genInfo("Verify the Suboptions present in tcpdump or not")
        if tcpdump_data is None or '': assert_true(False,"Tcpdump data is empty , No data received")
        verification_data = {
            suboption1 : 'SubOption 1',
            suboption5 : 'SubOption 5',
            suboption10 : 'SubOption 10',
            suboption11 : 'SubOption 11',
            suboption150 : 'SubOption 150',
            suboption151 : 'SubOption 151',
            suboption152 : 'SubOption 152'
        }

        for condition, i in verification_data.items():
            if condition:
                assert_true(i in tcpdump_data,
                            f"{i} is not present in discover data under suboption 82")
            else:
                assert_false(i in tcpdump_data,
                            f"{i} is present in discover data under suboption 82")

    def VerifyDHCPRenewal(self,dhcp_data=None,suboption11=False,dhcp_relay_ip=None):
        if dhcp_relay_ip is None:
            assert_true(False,"DHCP Relay IP is not provided")
        self.step.genStep("Verify DHCP is getting Renewed or not")
        ack_pattern = rf"DHCPACK of \d{{1,3}}\.\d{{1,3}}\.\d{{1,3}}\.\d{{1,3}} from {re.escape(dhcp_relay_ip)}"
        match = re.findall(ack_pattern,dhcp_data)
        assert_true(len(match)!=0,"Ip is not provided by DHCP Server")
        self.step.genInfo("Verify renewal request")
        if suboption11:
            self.step.genStep("Verify that DHCP relay agent is acting as a proxy for the DHCP server to process unicast lease renewals as Sub-Option11 is enabled under Option 82")
            ack_pattern = rf"DHCPACK of \d{{1,3}}\.\d{{1,3}}\.\d{{1,3}}\.\d{{1,3}} from {re.escape(dhcp_relay_ip)}"
            match = re.findall(ack_pattern, dhcp_data)
            assert_true(len(match) > 1, "Ip is not getting renewed by DHCP Relay Agent as a proxy for DHCP Server")
            self.step.genInfo("Verify that the renewal request is only sent to DHCP Relay as SubOption 11 is enabled (Suboption 11 (Server ID Override Suboption): Allows the DHCP relay agent to act as a proxy for the DHCP server to process unicast lease renewals)")
            ack_pattern = rf"DHCPACK of \d{{1,3}}\.\d{{1,3}}\.\d{{1,3}}\.\d{{1,3}} from {re.escape(self.tb_para['WINDOWS-ETH1'])}"
            match = re.findall(ack_pattern, dhcp_data)
            assert_true(len(match) == 0, "Ip is getting renewed by DHCP Server even after the suboption 11 is enabled")
        else:
            ack_pattern = rf"DHCPACK of \d{{1,3}}\.\d{{1,3}}\.\d{{1,3}}\.\d{{1,3}} from {re.escape(self.tb_para['WINDOWS-ETH1'])}"
            match = re.findall(ack_pattern, dhcp_data)
            assert_true(len(match) != 0, "Ip is not getting renewed by DHCP Server")

    def ReleaseDHCPip(self,tg_sess=None,interface_name="eth1"):
        self.step.genStep("Release the dhcp ip")
        tg_sess.execute(f'timeout 15 dhclient -d {interface_name} -r')
        time.sleep(60)

    def addIntersegment_DNAT(self, src_segment="", dst_segment="", dst_ip="", trans_dst_ip="", acl="", priority="20000"):
        self.step.genStep("Adding InterVrf DNAT rule from %s to %s" % (src_segment, dst_segment))
        src_seg_id = self.get_segment_id(segment=src_segment)
        dst_seg_id = str(self.get_segment_id(segment=dst_segment))
        dnat_data = {
                      priority: {
                        "match": {
                          "acl": acl,
                          "matchstr": {
                            "dst_ip": dst_ip + "/24"
                          }
                        },
                        "set": {
                          "dst_vrf": dst_seg_id,
                          "trans_dst_ip": trans_dst_ip
                        },
                        "comment": "",
                        "enable": True,
                        "gms_marked": True,
                        "misc": ""
                      }
                    }
        postGmsRestSession(GmsRestURL.VRF_DNAT % str(src_seg_id), dnat_data)
        self.step.genInfo("Waiting for DNAT settings to get pushed to all appliances")
        time.sleep(60)  # waiting for DNAT setting to get push to all appliances from orchestrator
        self.step.genInfo("InterVrf DNAT rule added from %s to %s" % (src_segment,dst_segment))

    def enable_locan_lan_wan_subnet(self,nepk=''):
        routing_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % nepk)
        for i in routing_data['auto_subnet']['vrf']:
            routing_data['auto_subnet']['vrf'][i]['add_local_lan']=True
            routing_data['auto_subnet']['vrf'][i]['add_local_wan'] = True
            routing_data['auto_subnet']['vrf'][i]['rtmap_to_subshare'] = routing_data['auto_subnet']['rtmap_to_subshare']
        post_rest = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % nepk, routing_data)
        self.step.genInfo(post_rest)

    def dhcp_relay_suboption_init(self):
        self.dep_interfaces=self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_vrfs = self.drive_data['dep_vrfs']
        self.dep_zones = self.drive_data['dep_zones']
        self.base_vrfs = self.drive_data['dep_vrfs']
        self.base_zones = self.drive_data['dep_zones']

    def get_network_address(self,ip, mask):
        network = ipaddress.IPv4Network(ip + '/' + mask, strict=False)
        return str(network.network_address)
