from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_zscaler_orchestration_temp import SystemZscalerOrchTemp
import lab_credentials
import json

class SystemVxoa3rdPartyIPSecTemp(SystemZscalerOrchTemp, FlowsHelpers, object):
    """
    Steps of this template:
    1. In Zscaler Portal, add VPN credential (FQDN or IP type)
    2. In Zscaler Portal, add location and associate it with VPN credential
    3. Activate the changes
    4. Add internal subnet
    5. Add services, primary and secondary ones
    6. Add overlay and apply it to appliance
    7. Create 2 passthrough tunnels with the services configured
    8. Verify the tunnels are up and active
    9. Send ping traffic to box.com
    10. Verify the flow is using the primary 3rd party IPSec tunnel

    author: yizhang
    """

    def init(self):
        self.ike_preshared_key = None
        self.ike_auth = None
        self.ike_encryption = None
        self.ike_dh = None
        self.ike_lifetime = None
        self.ike_dpd_delay = None
        self.ike_dpd_retry = None
        self.ike_identifier_type = None
        self.ike_identifier = None
        self.ike_mode = None
        self.ipsec_auth = None
        self.ipsec_encryption = None
        self.ipsec_replay = None
        self.ipsec_lifetime = None
        self.ipsec_pfs_enable = None
        self.ipsec_pfs = None

    def before(self):
        pass

    def after(self):
        pass

    def restore(self):
        pass

    def deleteLocationsFromZscaler(self):
        self.step.genStep("Delete the location from Zscaler.")
        locations = self.zs.getZscalerSession(ZscalerRest.LOCATIONS)
        time.sleep(5)
        for location in locations:
            self.zs.deleteZscalerSession(ZscalerRest.LOCATIONS + "/" + str(location['id']))
            time.sleep(5)

    def deleteVpnCredentialsFromZscaler(self):
        self.step.genStep("Delete the VPN credentials from Zscaler.")
        self.deleteLocationsFromZscaler()
        current_credentials = self.zs.getZscalerSession(ZscalerRest.VPN_CREDENTIALS)
        time.sleep(5)
        for credential in current_credentials:
            self.zs.deleteZscalerSession(ZscalerRest.VPN_CREDENTIALS + "/" + str(credential['id']))
            time.sleep(5)

    def addLocationsToZscaler(self):
        self.step.genStep("Add location to Zscaler.")
        credentials = self.zs.getZscalerSession(ZscalerRest.VPN_CREDENTIALS)
        time.sleep(3)
        credential_group = []
        for credential in credentials:
            c_id = credential['id']
            c_type = credential['type']
            c_fqdn = credential['fqdn']
            if credential['fqdn'] == self.fqdn[0]:
                credential_group.append({"id": c_id, "type": c_type, "fqdn": c_fqdn})
        location = {}
        location['country'] = "UNITED_STATES"
        location['tz'] = "UNITED_STATES_AMERICA_LOS_ANGELES"
        location['state'] = "California"
        location['name'] = self.sps[0]['name']
        location['vpnCredentials'] = credential_group
        self.zs.postZscalerSession(ZscalerRest.LOCATIONS, location)
        time.sleep(3)

    def addVpnCredentialsToZscaler(self):
        self.step.genStep("Add FQDN VPN credentials to Zscaler.")
        for fqdn in self.fqdn:
            data = {
                "type": "UFQDN",
                "preSharedKey": self.preshared_key,
                "fqdn": fqdn,
                "comments": "For 3rd Party IPSec automation"
            }
            self.zs.postZscalerSession(ZscalerRest.VPN_CREDENTIALS, data)
            time.sleep(3)

    def setService(self, services):
        self.step.genStep("Set services %s." % services)
        service_data = {}
        for i, service in enumerate(services):
            service_data.update({self.service_id[i]: {"name": service}})
        postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, service_data)
        if services == []:
            postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, {})

    def applyOverlay(self):
        self.step.genStep("Add overlay and apply it to the appliance.")
        if self.ol == None:
            self.ol = {'name': self.ol_name,
                       'wanPorts': {"primary": ['2'], "backup": []},
                       'internetPolicy': {"policyList": [self.service_id[0], self.service_id[1], "local_breakout",
                                                         "backhaul_via_overlay"],
                                          "localBreakout": {"primary": ['1', '2'], "backup": []}},
                       'match': {'interfaceLabel': '4'}}
        self.ol_id = self.gms_rest.addOverlay(self.ol)
        self.gms_rest.addApplyOverlays(nepk=self.nepk, overlayid=self.ol_id)

    def createPtTunnel(self, sp_index=0):
        if not isinstance(self.ike_identifier, list):
            self.ike_identifier = self.ike_identifier.split()

        for i, pt_tunnel in enumerate(self.pt_tunnel):
            self.step.genStep("Create 3rd party ipsec tunnel: %s on %s" % (pt_tunnel, self.sps[sp_index]['name']))
            self.step.genInfo("General - Local IP: %s, Remote IP: %s, Service: %s" % (
                self.local_ip[i], self.remote_ip[i], self.service[i]))
            self.step.genInfo(
                "IKE - Preshared Key: %s, Auth: %s, Encry: %s, DH: %s, Lifetime: %s, DPD relay: %s, DPD retry: %s, Local Identifier: %s, %s, Remote Identifier: %s, Mode: %s" % (
                    self.ike_preshared_key,
                    self.ike_auth, self.ike_encryption, self.ike_dh, self.ike_lifetime, self.ike_dpd_delay,
                    self.ike_dpd_retry, self.ike_identifier_type, self.ike_identifier, self.ike_identifier_remote,
                    self.ike_mode))
            self.step.genInfo(
                "IPSec - Auth: %s, Encry: %s, Replay: %s, Lifetime: %s, Lifebytes: %s, PFS enable: %s, PFS: %s." % (
                    self.ipsec_auth, self.ipsec_encryption, self.ipsec_replay, self.ipsec_lifetime,
                    self.ipsec_lifebytes,
                    self.ipsec_pfs_enable, self.ipsec_pfs))
            tunnel = {
                pt_tunnel:
                    {
                        "alias": pt_tunnel,
                        "mode": "ipsec_ip",
                        "source": self.local_ip[i],
                        "destination": self.remote_ip[i],
                        "peername": self.service[i],
                        "admin": "down",
                        "max_bw_auto": self.pt_tunnel_max_bw_auto,
                        "max_bw": self.pt_tunnel_max_bw,
                        "nat_mode": "none",
                        "ipsec_enable": True,
                        "ipsec":
                            {
                                "security":
                                    {
                                        "ah": {"algorithm": self.ipsec_auth},
                                        "esp": {"algorithm": self.ipsec_encryption}
                                    },
                                "lifetime": self.ipsec_lifetime,
                                "lifebytes": self.ipsec_lifebytes,
                                "pfs": self.ipsec_pfs_enable,
                                "pfsgroup": self.ipsec_pfs,
                                "ike_aalg": self.ike_auth,
                                "ike_ealg": self.ike_encryption,
                                "dhgroup": self.ike_dh,
                                "ike_lifetime": self.ike_lifetime,
                                "dpd_delay": self.ike_dpd_delay,
                                "dpd_retry": self.ike_dpd_retry,
                                "id_type": self.ike_identifier_type,
                                "id_str": self.ike_identifier[i],
                                "exchange_mode": self.ike_mode,
                                "ike_id_local": self.ike_identifier[i],
                                "ike_id_remote": ""
                            },
                        "ipsec_arc_window": self.ipsec_replay,
                        "presharedkey": self.ike_preshared_key
                    }
            }
            appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tunnel, self.sps[sp_index])
            if self.beyond820:
                self.spsessions[sp_index].execute(
                    "interface tunnel %s ipsec ike-version %s" % (pt_tunnel, self.ike_version))
                self.spsessions[sp_index].execute(
                    "interface tunnel %s ipsec ike-id-remote %s" % (pt_tunnel, self.ike_identifier_remote[i]))
                if self.ike_identifier_local:
                    self.spsessions[sp_index].execute(
                        "interface tunnel %s ipsec ike-id-local %s" % (pt_tunnel, self.ike_identifier_local[i]))
            self.spsessions[sp_index].execute("interface tunnel %s admin up" % pt_tunnel)

    def verifyTunnelUp(self, sp_index=0):
        self.step.genStep("Verify tunnels are up.")
        for pt_tunnel in self.pt_tunnel:
            assert_true(self.tun_cli.verifyTunnelUp(self.spsessions[sp_index], pt_tunnel, loops=40, interval=10))

    def deleteTunnel(self):
        self.step.genStep("Delete tunnels.")
        for sess in self.spsessions:
            for pt_tunnel in self.pt_tunnel:
                sess.execute("no interface tunnel %s" % pt_tunnel)

    def adminDownTunnel(self, tunnel, down=True, sp_index=0):
        self.step.genStep("Admin %s tunnel %s." % ('down' if down else 'up', tunnel))
        self.spsessions[sp_index].execute("interface tunnel %s admin %s" % (tunnel, "down" if down else "up"))
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def setInternalSubnets(self, subnets=[]):
        self.step.genStep("Set internal subnets: %s." % subnets)
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, {'subnets': subnets})

    def sendFlows(self):
        self.step.genStep("Send traffic to a domain name: curl --limit-rate 1B -k -L %s." % self.domain_name)
        self.tg['tgsess'].execute("nohup curl --limit-rate 1B -k -L %s &" % self.domain_name)
        self.step.genInfo("Sleep 2 seconds.")
        time.sleep(2)

    def abortFlows(self, sp_index=0):
        self.step.genStep("Stop the traffic.")
        logging.info("Execute \"killall -9 curl iperf ping\" on %s" % self.tg['name'])
        self.tg['tgsess'].execute("killall -9 curl iperf ping")
        self.spsessions[sp_index].execute("active-flows reset-all")

    def verifyFlowsCount(self, expected, loops=10, interval=10, ports=['80'], sp_index=0):
        self.step.genStep("Verify %s flows are generated(ports: %s)." % (expected, ports))
        for i in range(loops):
            flows_rest = applianceGetBySp(RestURL.FLOWS, self.sps[sp_index])['flows']
            # self.step.genInfo(flows_rest)
            self.flows = []
            for port in ports:
                self.flows += [x for x in flows_rest if port in [str(x[10]), str(x[17])] and self.tg['datapath_ip'] in [x[9], x[16]]]
            if len(self.flows) == expected:
                return True
            logging.info("---------Loop %s: %s." % (i + 1, self.flows))
            time.sleep(interval)
        return False

    def getFlowDetailRest(self, port, index=0, sp_index=0):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        self.step.genStep("Get flow details(port: %s)." % port)
        flow = sorted(self.flows, key=lambda x: x[0])[index]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), self.sps[sp_index])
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
        self.step.genInfo("Flow Detail Rest info: %s" % details['General'])
        return details

    def verifyFlowDetail(self, count=1, index=0, sp_index=0):
        if not self.verifyFlowsCount(count, ports=[self.port], sp_index=sp_index):
            return False
        act_details = self.getFlowDetailRest(self.port, index, sp_index=sp_index)['General']
        if self.route_map:
            self.step.genInfo("Route-Map, act: %s, exp: %s." % (
                act_details['Route']['Map Name'], self.route_map))
            if act_details['Route']['Map Name'] != self.route_map:
                return False
        #if self.route_priority:
        if False:
            key = "Priority in Map" if "Priority in Map" in act_details['Route'] else "Priority in Map (ACL)"
            act_details['Route'][key] = re.sub(r"\s.*\)", "", act_details['Route'][key]) if "Priority in Map" not in act_details[
                'Route'] else act_details['Route'][key]
            self.step.genInfo("Route-%s, act: %s, exp: %s." % (key,
                act_details['Route'][key], self.route_priority))
            if act_details['Route'][key] != self.route_priority:
                return False
        if self.route_internet_flow:
            self.step.genInfo("Route-Internet flow, act: %s, exp: %s." % (
                act_details['Route']['Internet flow'], self.route_internet_flow))
            if act_details['Route']['Internet flow'] != self.route_internet_flow:
                return False
        if self.route_wan_routing:
            self.step.genInfo("Route-WAN routing, act: %s, exp: %s." % (
                re.sub(r'\s*\(.*\)', '', act_details['Route']['WAN routing']), self.route_wan_routing))
            if re.sub(r'\s*\(.*\)', '', act_details['Route']['WAN routing']) != self.route_wan_routing:
                return False
        if self.route_lan_routing:
            self.step.genInfo("Route-LAN routing, act: %s, exp: %s." % (
                act_details['Route']['LAN routing'], self.route_lan_routing))
            if act_details['Route']['LAN routing'] != self.route_lan_routing:
                return False
        return True

    def configMaxTcpMss(self, tcp_mss=None):
        self.step.genStep('Config tcp-mss on appliance: %s.' % tcp_mss)
        if tcp_mss is None:
            tcp_mss = "9000"
        self.spsessions[0].execute("system max-tcp-mss %s" % tcp_mss)

    def startTcpdump(self):
        self.step.genStep("Start tcpdump on lan0.")
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("killall -9 tcpdump")
        time.sleep(2)
        self.spsessions[0].execute("tcpdump -nn -i lan0 > /tmp/p1.pcap &")
        applianceShellToCli(self.spsessions[0])

    def abortTcpdump(self):
        self.step.genStep("Abort tcpdump.")
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("killall -9 tcpdump")
        self.step.genStep("Verify log with tcpmss value returned.")
        if self.beyond0000 or self.beyond830:
            self.output = self.spsessions[0].execute("cat /tmp/p1.pcap | grep 'seq' | grep ':' | grep 'length' | head -n 100")
        else:
            self.output = self.spsessions[0].execute("cat /tmp/p1.pcap | grep ') ack' | grep -v 'sackOK'")
        applianceShellToCli(self.spsessions[0])
        # assert_true(self.output)
        return self.output

    def verifyTcpmss(self):
        self.step.genStep("Verify Tcpmss value is correct.")
        output = random.sample(self.output.splitlines(), 3)
        for line in output:
            if self.beyond0000 or self.beyond830:
                act_tcpmss = re.findall(r'length (\d+)', line)[0]
            else:
                act_tcpmss = re.findall(r'\((\d+)\)', line)[0]
            self.step.genInfo("Tcpmss - act: %s, exp: %s." % (act_tcpmss, self.tcpmss))
            assert_true(int(act_tcpmss) <= int(self.tcpmss))

    def runFlowTest(self, sp_index=0):
        for i in range(20):
            self.step.genStep("Flow Test: run #%s/20." % (i + 1))
            self.sendFlows()
            self.step.genInfo("Sleep for 5 seconds.")
            time.sleep(5)
            flag = self.verifyFlowDetail(sp_index=sp_index)
            if flag:
                self.verifyFlowsBw()
                self.abortFlows(sp_index=sp_index)
                break
            self.abortFlows(sp_index=sp_index)
        self.step.genStep("All flow details are expected: %s." % flag)
        assert_true(flag)

    def deleteCfgSubnets(self, spsession):
        """
        Delete all subnets configured by user.
        :param spsession:
        :return:
        """
        subnets = spsession.execute("show subnet dump")
        cfg_subnets = re.findall('([0-9./]+|default) via ([0-9.]+).*CFG', subnets) + re.findall(
            r'^([0-9./]+|default) dev.*CFG', subnets, re.M)
        for sub in cfg_subnets:
            if len(sub) == 2:
                spsession.execute("no subnet %s nexthop %s" % (('0.0.0.0/0') if sub[0] == 'default' else sub[0], sub[1]))
            else:
                spsession.execute("no subnet %s" % (('0.0.0.0/0') if sub == 'default' else sub))

    def addSubnets(self):
        #self.spsessions[0].execute("subnet 0.0.0.0/0 nexthop %s dir from-wan" % self.tb_params["ecv1-wan0-gw"])
        self.spsessions[0].execute(("subnet 0.0.0.0/0 nexthop 0.0.0.0 dir any"))
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def enableInternalHairpin(self):
        self.spsessions[0].execute("system int-hairpin enable")

    def paloAltoUpdate(self, session, ike_auth='sha1', ipsec_auth='sha1', ike_encry='aes-128-cbc',
                       ipsec_encry='aes-128-cbc'):
        self.step.genStep("Configure Paloalto ike auth: %s, ipsec auth: %s, ike encry: %s, ipsec encry: %s." % (
            ike_auth, ipsec_auth, ike_encry, ipsec_encry))
        session.execute("configure")
        session.execute(
            "delete template Remote_Network_Template config network ike crypto-profiles ike-crypto-profiles Automation hash")
        session.execute(
            "delete template Remote_Network_Template config network ike crypto-profiles ike-crypto-profiles Automation encryption")
        session.execute(
            "delete template Remote_Network_Template config network ike crypto-profiles ipsec-crypto-profiles Automation esp authentication")
        session.execute(
            "delete template Remote_Network_Template config network ike crypto-profiles ipsec-crypto-profiles Automation esp encryption")
        session.execute(
            "set template Remote_Network_Template config network ike crypto-profiles ike-crypto-profiles Automation hash %s" % ike_auth)
        session.execute(
            "set template Remote_Network_Template config network ike crypto-profiles ike-crypto-profiles Automation encryption %s" % ike_encry)
        session.execute(
            "set template Remote_Network_Template config network ike crypto-profiles ipsec-crypto-profiles Automation esp authentication %s" % ipsec_auth)
        session.execute(
            "set template Remote_Network_Template config network ike crypto-profiles ipsec-crypto-profiles Automation esp encryption %s" % ipsec_encry)
        session.execute("commit", timeout=60)
        session.execute("exit")
        session.execute("commit-all template name Remote_Network_Template")
        session.execute(
            "commit-all shared-policy merge-with-candidate-cfg no include-template yes force-template-values no device-group Remote_Network_Device_Group")
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def paloAltoUpdateIdentifier(self, session, id_type=None, id_match=None, mode=None):
        if id_type == None and id_match == None and mode == None:
            id_type = 'ipaddr'
            id_match = self.drive_data['public_ip'][0]
            mode = 'main'
        self.step.genStep("Configure ike identifier - type: %s, match: %s, mode: %s." % (id_type, id_match, mode))
        session.execute("configure")
        session.execute(
            "delete template Remote_Network_Template config network ike gateway Automation-Primary peer-id id")
        session.execute(
            "delete template Remote_Network_Template config network ike gateway Automation-Primary peer-id type")
        session.execute(
            "delete template Remote_Network_Template config network ike gateway Automation-Primary protocol ikev1 exchange-mode")
        session.execute(
            "set template Remote_Network_Template config network ike gateway Automation-Primary peer-id type %s id %s" % (
                id_type, id_match))
        session.execute(
            "set template Remote_Network_Template config network ike gateway Automation-Primary protocol ikev1 exchange-mode %s" % mode)
        session.execute("commit", timeout=60)
        session.execute("exit")
        session.execute("commit-all template name Remote_Network_Template")
        session.execute(
            "commit-all shared-policy merge-with-candidate-cfg no include-template yes force-template-values no device-group Remote_Network_Device_Group")
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def paloAltoUpdateIPSec(self, session, lt_mins='360', lt_bytes='0', pfs='group14'):
        self.step.genStep("Configure lifetime mins: %s, lifetime bytes: %s, pfs: %s." % (lt_mins, lt_bytes, pfs))
        session.execute("configure")
        session.execute(
            "delete template Remote_Network_Template config network ike crypto-profiles ipsec-crypto-profiles Automation lifetime")
        session.execute(
            "delete template Remote_Network_Template config network ike crypto-profiles ipsec-crypto-profiles Automation lifesize")
        session.execute(
            "delete template Remote_Network_Template config network ike crypto-profiles ipsec-crypto-profiles Automation dh-group")
        session.execute(
            "set template Remote_Network_Template config network ike crypto-profiles ipsec-crypto-profiles Automation dh-group %s" % pfs)
        session.execute(
            "set template Remote_Network_Template config network ike crypto-profiles ipsec-crypto-profiles Automation lifetime minutes %s" % lt_mins)
        if lt_bytes != '0':
            session.execute(
                "set template Remote_Network_Template config network ike crypto-profiles ipsec-crypto-profiles Automation lifesize mb %s" % lt_bytes)
        session.execute("commit", timeout=60)
        session.execute("exit")
        session.execute("commit-all template name Remote_Network_Template")
        session.execute(
            "commit-all shared-policy merge-with-candidate-cfg no include-template yes force-template-values no device-group Remote_Network_Device_Group")
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def disableEnforceOverlay(self):
        if self.beyond819:
            list(map(lambda x: x.execute("system enforce-overlay disable"), self.spsessions))

    def updateHairpin1Para(self):
        pass

    def updateHairpin2Para(self):
        pass

    def changeDeployment(self):
        pass

    def addRoutePolicy(self):
        pass

    def verifyFlowsBw(self):
        pass

    def setFirewallMode(self, interface, mode):
        self.step.genStep("Set interface %s to firewall mode %s. 0-Allow All, 1-Harden, 2-Stateful, 3-Stateful+SNAT")
        deploy = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        for intf in deploy['modeIfs']:
            if intf['ifName'] == interface:
                dev_num = intf['devNum']
                ip = intf['applianceIPs'][0]['ip']
        self.spsessions[0].execute('system router %s ip %s security-mode %s' % (dev_num, ip, mode))

    def getFirewallMode(self, interface):
        self.step.genStep("Get interface %s firewall mode." % interface)
        deploy = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        mode = 0
        for intf in deploy['modeIfs']:
            if intf['ifName'] == interface:
                mode = str(intf['applianceIPs'][0]['harden'])
        self.step.genInfo(
            "Interface %s firewall mode is %s. 0-Allow All, 1-Harden, 2-Stateful, 3-Stateful+SNAT" % (interface, mode))
        return mode

    def addRoutePolicyForAnotherPtTunnel(self):
        self.step.genStep("Add Route Policy with priority 10 and direct traffic to the secondary IPSec tunnel.")
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match matchstr any")
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.pt_tunnel[1])

    def getApplianceID(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        ids = []
        mgmt_ips = [ApMgmGlobals.getApplianceByIndex('1')['mgmt_addr'],
                    ApMgmGlobals.getApplianceByIndex('3')['mgmt_addr']]
        for mgmt_ip in mgmt_ips:
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        return ids

    def setupHA(self):
        ecv1_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "200000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True, "haIf": "lan1",
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0}}, "modeIfs": [
                {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                    {"ip": self.tb_params['ecv1-lan0-ip'], "mask": "24", "subif": None, "wanNexthop": "", "wanSide": False,
                     "lanSide": True, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "4", "maxBW": {},
                     "zone": 0, "comment": ""}]}, {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                   "applianceIPs": [{"ip": self.tb_params["ecv1-wan0-ip"], "mask": "26", "subif": None,
                                                                     "wanNexthop": self.tb_params["ecv1-wan0-gw"], "wanSide": True,
                                                                     "lanSide": False, "dhcp": False, "harden": 0,
                                                                     "behindNAT": "none", "label": "1",
                                                                     "maxBW": {"inbound": "100000",
                                                                               "outbound": "100000"}, "zone": 0,
                                                                     "comment": ""}]},
                {"devNum": "rtr3", "ifName": "lan1", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_2855')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
                     "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
                     "zone": 0, "vlan": 100}], "side": "lan"}, {"devNum": "rtr4", "ifName": "lan1", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_2857')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2858')), "dhcp": False, "lanSide": False,
                     "wanSide": True, "label": "2", "harden": 0, "behindNAT": "none",
                     "maxBW": {"outbound": "100000", "inbound": "100000"}, "haif": True, "zone": 0, "vlan": 101}],
                                                                "side": "wan"}], "dpRoutes": []}
        ecv3_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "200000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True, "haIf": "lan1",
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0}}, "modeIfs": [
                {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                    {"ip": self.tb_params['ecv3-lan0-ip'], "mask": "24", "subif": None, "wanNexthop": "", "wanSide": False,
                     "lanSide": True, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "4", "maxBW": {},
                     "zone": 0, "comment": ""}]}, {"devNum": "rtr4", "ifName": "wan0", "ifSide": "wan",
                                                   "applianceIPs": [{"ip": self.tb_params["ecv3-wan0-ip"], "mask": "24", "subif": None,
                                                                     "wanNexthop": self.tb_params["ecv3-wan0-gw"], "wanSide": True,
                                                                     "lanSide": False, "dhcp": False, "harden": 0,
                                                                     "behindNAT": "none", "label": "2",
                                                                     "maxBW": {"inbound": "100000",
                                                                               "outbound": "100000"}, "zone": 0,
                                                                     "comment": ""}]},
                {"devNum": "rtr2", "ifName": "lan1", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_2854')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2855')), "dhcp": False, "lanSide": False,
                     "wanSide": True, "label": "1", "harden": 0, "behindNAT": "none",
                     "maxBW": {"outbound": "100000", "inbound": "100000"}, "haif": True, "zone": 0, "vlan": 100}],
                 "side": "wan"}, {"devNum": "rtr3", "ifName": "lan1", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_2858')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
                     "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
                     "zone": 0, "vlan": 101}], "side": "lan"}], "dpRoutes": []}
        ha_data = {"0": {"appliances": [{"nePk": self.ecv1_ne, "haIf": "lan1"}, {"nePk": self.ecv3_ne, "haIf": "lan1"}],
                         "subnet": self.ha_subnet}}
        for i in range(10):
            try:
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecv1_ne, ecv1_deployment)
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecv3_ne, ecv3_deployment)
                postGmsRestSession(GmsRestURL.HAGROUPS, ha_data)
                break
            except Exception as e:
                self.step.genStep("Failed to apply HA deployment: %s." % e)
                self.step.genStep("Sleep 30 seconds and try again.")
                time.sleep(30)
        if i == 9:
            raise Exception("Failed to apply HA deployment.")

    def restoreHADeployment(self):
        ecv1_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "200000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0}}, "modeIfs": [
                {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                    {"ip": self.tb_params['ecv1-lan0-ip'], "mask": "24", "subif": None, "wanNexthop": "", "wanSide": False,
                     "lanSide": True, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "4", "maxBW": {},
                     "zone": 0, "comment": ""}]}, {"devNum": "rtr3", "ifName": "lan1", "ifSide": "lan",
                                                   "applianceIPs": [
                                                       {"ip": self.tb_params['ecv1-lan1-ip'], "mask": "24", "vlan": "", "subif": None,
                                                        "wanNexthop": "", "wanSide": False, "lanSide": True,
                                                        "dhcp": False, "harden": 0, "behindNAT": "none", "label": "",
                                                        "maxBW": {}, "zone": 0, "comment": ""}]},
                {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan", "applianceIPs": [
                    {"ip": self.tb_params["ecv1-wan0-ip"], "mask": "26", "subif": None, "wanNexthop": self.tb_params["ecv1-wan0-gw"], "wanSide": True,
                     "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "1",
                     "maxBW": {"inbound": "100000", "outbound": "100000"}, "zone": 0, "comment": ""},
                    {"ip": self.tb_params["ecv1-wan0-sub-ip"], "mask": "26", "vlan": "", "subif": None, "wanNexthop": self.tb_params["ecv1-wan0-gw"],
                     "wanSide": True, "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "3",
                     "maxBW": {"inbound": "100000", "outbound": "100000"}, "zone": 0, "comment": ""}]},
                {"devNum": "rtr4", "ifName": "wan1", "ifSide": "wan", "applianceIPs": [
                    {"ip": self.tb_params["ecv1-wan1-ip"], "mask": "24", "vlan": "", "subif": None, "wanNexthop": self.tb_params['rtr1-eth1'],
                     "wanSide": True, "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "2",
                     "maxBW": {"inbound": "100000", "outbound": "100000"}, "zone": 0, "comment": ""}]}], "dpRoutes": []}
        ecv3_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "200000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0}}, "modeIfs": [
                {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                    {"ip": self.tb_params["ecv3-lan0-ip"], "mask": "24", "subif": None, "wanNexthop": "", "wanSide": False,
                     "lanSide": True, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "4", "maxBW": {},
                     "zone": 0, "comment": ""}]}, {"devNum": "rtr2", "ifName": "lan1", "ifSide": "lan",
                                                   "applianceIPs": [
                                                       {"ip": self.tb_params["ecv3-lan1-ip"], "mask": "24", "vlan": "", "subif": None,
                                                        "wanNexthop": "", "wanSide": False, "lanSide": True,
                                                        "dhcp": False, "harden": 0, "behindNAT": "none", "label": "",
                                                        "maxBW": {}, "zone": 0, "comment": ""}]},
                {"devNum": "rtr4", "ifName": "wan0", "ifSide": "wan", "applianceIPs": [
                    {"ip": self.tb_params["ecv3-wan0-ip"], "mask": "24", "subif": None, "wanNexthop": self.tb_params["ecv3-wan0-gw"], "wanSide": True,
                     "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "",
                     "maxBW": {"inbound": "100000", "outbound": "100000"}, "zone": 0, "comment": ""}]},
                {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan", "applianceIPs": [
                    {"ip": self.tb_params["ecv3-wan1-ip"], "mask": "24", "vlan": "", "subif": None, "wanNexthop": self.tb_params['rtr1-eth2'],
                     "wanSide": True, "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "",
                     "maxBW": {"inbound": "100000", "outbound": "100000"}, "zone": 0, "comment": ""},
                    {"ip": self.tb_params['ecv3-wan1-vlan-ip'], "mask": "24", "vlan": "10", "subif": None, "wanNexthop": self.tb_params['rtr1-eth2-vlan-ip'],
                     "wanSide": True, "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "",
                     "maxBW": {"inbound": "100000", "outbound": "100000"}, "zone": 0, "comment": ""}]}], "dpRoutes": []}

        for i in range(10):
            try:
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecv1_ne, ecv1_deployment)
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecv3_ne, ecv3_deployment)
                postGmsRestSession(GmsRestURL.HAGROUPS, {})
                break
            except Exception as e:
                self.step.genStep("Failed to restore deployment: %s." % e)
                self.step.genStep("Sleep 30 seconds and try again.")
                time.sleep(30)
        if i == 9:
            raise Exception("Failed to restore deployment.")

    def verifyTunnelForHA(self):
        tunnel_for_ha = ['Passthrough_MPLS1_ForHA', 'Passthrough_INET1_ForHA']
        for index, tunnel in enumerate(tunnel_for_ha):
            self.step.genStep("Verify tunnel %s is up." % tunnel)
            flag = False
            for loop in range(10):
                response = self.spsessions[index].execute("show interfaces tunnel %s summary" % tunnel)
                if 'Up -' in response:
                    flag = True
                    break
                self.step.genInfo("Sleep 10 seconds.")
                time.sleep(10)
            assert_true(flag, "Tunnel %s is not up as expected." % tunnel)

    def changeVRRPPriority(self, priority, role, sp_index):
        self.step.genStep("Change VRRP priority to %s." % priority)
        self.spsessions[sp_index].execute("interface lan0 vrrp 100 priority %s" % priority)
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)
        self.step.genStep("Verify appliance role is changed to %s." % role)
        response = self.spsessions[sp_index].execute("show vrrp brief")
        return (role in response)

    def configVRRP(self):
        self.sps = [ApMgmGlobals.getApplianceByIndex('1'), ApMgmGlobals.getApplianceByIndex('2'),
                    ApMgmGlobals.getApplianceByIndex('3')]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        spa_commands = ['interface lan0 vrrp 100 ip %s' % self.tb_params['ecv1-ecv3-vrrp-ip'],
                        'interface lan0 vrrp 100 admin up',
                        'no interface lan0 vrrp 100 debug packet-trace',
                        'interface lan0 vrrp 100 description ""',
                        'interface lan0 vrrp 100 preempt',
                        'interface lan0 vrrp 100 priority 160',
                        'interface lan0 vrrp 100 timers advertise 1',
                        'interface lan0 vrrp 100 timers holddown 10']
        list(map(lambda x: self.spsessions[0].execute(x), spa_commands))

        spc_commands = ['interface lan0 vrrp 100 ip %s' % self.tb_params['ecv1-ecv3-vrrp-ip'],
                        'interface lan0 vrrp 100 admin up',
                        'no interface lan0 vrrp 100 debug packet-trace',
                        'interface lan0 vrrp 100 description ""',
                        'interface lan0 vrrp 100 preempt',
                        'interface lan0 vrrp 100 priority 12',
                        'interface lan0 vrrp 100 timers advertise 1',
                        'interface lan0 vrrp 100 timers holddown 10']
        list(map(lambda x: self.spsessions[2].execute(x), spc_commands))

    def modifyZscalerPollingInterval(self, polling_interval=None):
        if polling_interval == None:
            polling_interval = 600
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_POLLINGINTERVAL, {"pollingInterval":polling_interval})

    def addZscalerSubscription(self):
        self.step.genStep("Verify zscaler portal is connected.")
        subscription = {
            "cloud": ZscalerRest.PORTAL_NAME,
            "username": ZscalerRest.USERNAME,
            "password": ZscalerRest.PASSWORD,
            "partnerKey": ZscalerRest.ORIG_KEY,
            "domain": ZscalerRest.DOMAIN_NAME
        }
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_SUBSCRIPTION, subscription)

        for i in range(10):
            self.step.genInfo("Sleep 5 seconds.")
            time.sleep(5)
            connectivity = int(getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONNECTIVITY)['connectivity'])
            if connectivity == 1:
                self.step.genInfo("Zscaler portal is connected.")
                return True

        self.step.genInfo("Failed to connect to Zscaler portal.")
        return False

    def deleteZscalerSubscription(self):
        self.step.genStep("Remove Zscaler subscription.")
        for i in range(10):
            try:
                deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_SUBSCRIPTION)
                break
            except Exception as e:
                self.step.genStep("Failed to remove zscaler subscription, please wait for 10 seconds: %s." % e)
                time.sleep(10)

    def enableMultipleOrchForOneZscaler(self):
        self.step.genStep("Enable advanced property 'MultipleOrchestratorsForOneZscalerAccount'.")
        ap = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
        ap['MultipleOrchestratorsForOneZscalerAccount'] = True
        putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES, ap)

    def restoreMultipleOrchForOneZscaler(self):
        self.step.genStep("Restore advanced property 'MultipleOrchestratorsForOneZscalerAccount'.")
        ap = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
        ap['MultipleOrchestratorsForOneZscalerAccount'] = False
        putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES, ap)

    def setOrchestratorZscalerInterfaceLabels(self):
        self.step.genStep("Set interface labels for zscaler orchestration.")
        rest_data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONFIGURATION)
        rest_data['interfaces'] = [self.zscaler_interface_labels, []]
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONFIGURATION, rest_data)

    def verifyZscalerVpnCredentialLocationDeployed(self):
        self.step.genStep("Verify Zscaler Vpn Credential and Location are deployed.")
        result = False
        for i in range(1, 21):
            rest_data = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_VPNLOCATIONENDPOINTEXCEPTIONSETTING,
                                           [self.nepk])
            self.step.genInfo("rest_data is: %s" % rest_data)
            vpn_loc = json.loads(rest_data[0]['vpnLocation'])
            count = len(vpn_loc)
            if count == len(self.zscaler_interface_labels):
                for num, item in enumerate(vpn_loc.items()):
                    if num + 1 == count and "locationName" in item[1]:
                        self.step.genStep("Loop #%s: Done." % i)
                        result = True
                    else:
                        self.step.genStep("Loop #%s: in progress..." % i)
                        time.sleep(10)
                if result: break
            else:
                self.step.genStep("Loop #%s: in progress..." % i)
                time.sleep(10)
        assert_true(result)

    def verifyZscalerTunnelsState(self):
        self.step.genStep("Verify Zscaler tunnels are generated and the state is up - active.")
        for i in range(10):
            vpn_loc = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_VPNLOCATIONENDPOINTEXCEPTIONSETTING,
                                         [self.nepk])
            if 'generalInfo' in list(vpn_loc[0].keys()):
                fqdn = [json.loads(vpn_loc[0]['generalInfo'])['fqdn1'], json.loads(vpn_loc[0]['generalInfo'])['fqdn2']]
            else:
                try:
                    fqdn = [json.loads(vpn_loc[0]['fqdn'])[self.zscaler_interface_labels[0]]['fqdn1'],
                            json.loads(vpn_loc[0]['fqdn'])[self.zscaler_interface_labels[0]]['fqdn2']]
                    break
                except Exception as e:
                    self.step.genInfo("Sleep 5 seconds.")
                    time.sleep(5)
                    continue
        for i in range(1, 21):
            for num, t in enumerate(self.third_tunnel_name):
                state = self.spsessions[0].execute("show tunnel %s brief" % t)
                if state.count("Up - Active") == 1:
                    details = self.spsessions[0].execute("show tunnel %s configured" % t)
                    peer_name = "Zscaler_" + re.findall(r'.*_(.*_.*)', t)[0]
                    local_ip = self.zscaler_local_ips[0] if "MPLS1" in t else self.zscaler_local_ips[1]
                    remote_ip = fqdn[0] if "Z1" in t else fqdn[1]
                    assert_true(peer_name in details and local_ip in details and remote_ip in details)
                else:
                    self.step.genStep("Loop #%s: tunnel is building, please wait for 10 seconds." % i)
                    time.sleep(10)
                    break
            if num == len(self.third_tunnel_name) - 1: break

    def addLabels(self):
        list(map(lambda x: x.close(), self.spsessions))
        self.sps = [ApMgmGlobals.getApplianceByIndex('1'), ApMgmGlobals.getApplianceByIndex('2'),
                    ApMgmGlobals.getApplianceByIndex('3')]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        for i, sp in enumerate(self.sps):
            cmds = [x for x in sp['init_script'].splitlines() if 'label' in x]
            list(map(lambda x: self.spsessions[i].execute(x), cmds))

    def orchestrateGatewayOptions(self, enable=True):
        self.step.genStep("Orchestrate Gateway Options: %s." % enable)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ORCHESTRATEGATEWAYOPTIONS,
                           {"orchestrate": enable})

    def addSubLocations(self, sub_locations):
        self.step.genStep("Add sub locations: %s." % sub_locations)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_LOCATIONCONFIG, sub_locations)

    def verifySubLocationDeployed(self):
        self.step.genStep("Verify expected sub locations are deployed.")
        for i in range(30):
            act_sub_locations = []
            for nepk in self.nepks:
                sub_locations_act = postGmsRestSession(
                    GmsRestURL.THIRDPARTYSERVICES_ZSCALER_VPNLOCATIONENDPOINTEXCEPTIONSETTING, [nepk])
                vpn_location = json.loads(sub_locations_act[0]['vpnLocation'])
                wan_label_id = list(vpn_location.keys())[0]
                sub_locations = vpn_location[wan_label_id]['subLocations']
                tmp = []
                for sub_loc in sub_locations:
                    name = sub_loc['name']
                    subnet = sub_loc['ipAddresses'] if 'ipAddresses' in list(sub_loc.keys()) else ''
                    tmp.append([nepk, wan_label_id, name, subnet])
                act_sub_locations.append(tmp)
            self.step.genInfo("Loop #%s. Sub locations, act: %s, exp: %s." % (i+1, act_sub_locations, self.exp_sub_locations))
            if act_sub_locations == self.exp_sub_locations:
                self.step.genInfo("Expected sub locations are deployed.")
                break
            else:
                self.step.genInfo("Expected sub locations are not depolyed.")
                self.step.genInfo("Sleep 30 seconds.")
                time.sleep(30)
        assert_true(i != 29)

    def verifySubLocationsEmpty(self):
        exp_sub_locations = [[], [], []]
        self.step.genStep("Verify sub locations are cleared.")
        for i in range(30):
            act_sub_locations = []
            for nepk in self.nepks:
                sub_locations_act = postGmsRestSession(
                    GmsRestURL.THIRDPARTYSERVICES_ZSCALER_VPNLOCATIONENDPOINTEXCEPTIONSETTING, [nepk])
                vpn_location = json.loads(sub_locations_act[0]['vpnLocation'])
                wan_label_id = list(vpn_location.keys())[0]
                sub_locations = vpn_location[wan_label_id]['subLocations']
                act_sub_locations.append(sub_locations)
            self.step.genInfo("Loop #%s. Sub locations, act: %s, exp: %s." % (i+1, act_sub_locations, exp_sub_locations))
            if act_sub_locations == exp_sub_locations:
                self.step.genInfo("Sub locations are cleared.")
                break
            else:
                self.step.genInfo("Sub locations are not cleared.")
                self.step.genInfo("Sleep 30 seconds.")
                time.sleep(30)
        assert_true(i != 29)

    def getApplianceIDForZscaler(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        ids = []
        mgmt_ips = [ApMgmGlobals.getApplianceByIndex('1')['mgmt_addr'],
                    ApMgmGlobals.getApplianceByIndex('2')['mgmt_addr'],
                    ApMgmGlobals.getApplianceByIndex('3')['mgmt_addr']]
        for mgmt_ip in mgmt_ips:
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        return ids

    def restoreZscalerSubLocation(self):
        if self.zscalerSubLocationRestoration:
            self.addSubLocations([])
            self.verifySubLocationsEmpty()
            self.orchestrateGatewayOptions(enable=False)

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gms_rest = GmsRest()
        self.tun_cli = TunnelsCli()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = [ApMgmGlobals.getApplianceByIndex('1'), ApMgmGlobals.getApplianceByIndex('2')]

        # Handle the temporary login error: password refused
        for i in range(30):
            try:
                self.spsessions = [ApplianceSession(x) for x in self.sps]
                break
            except Exception as e:
                self.step.genInfo("Exception: %s." % e)
                self.step.genInfo("Sleep 30 seconds and re-login the appliances.")
                time.sleep(30)
        if i == 29:
            raise Exception("Exception: %s." % e)

        self.tg = createSpecificTgInfos(['TG3'], 'full')[0]
        self.remote_ip = self.drive_data['zen']
        self.local_ip = [self.tb_params['ecv1-wan0-ip'], self.tb_params['ecv1-wan0-ip']]
        self.public_ip = self.drive_data['public_ip']
        self.preshared_key = self.drive_data['preshared_key'][0]
        self.fqdn = self.drive_data['fqdn'][:1]
        self.service = self.drive_data['service']
        self.service_id = self.drive_data['service_id']
        self.orig_service = getGmsRestSession(GmsRestURL.OVERLAY_SERVICE)
        self.pt_tunnel = self.drive_data['pt_tunnel'][:2]
        self.ol_name = self.drive_data['overlay'][0]
        self.internal_subnets = self.drive_data['internal_subnets']
        self.ike_version = os.environ['IKE_VERSION'] if "IKE_VERSION" in os.environ else '1'
        self.route_map = 'map1'
        self.route_priority = '20000'
        self.route_internet_flow = 'Yes'
        self.route_wan_routing = self.pt_tunnel[0]
        self.route_lan_routing = 'lan0'
        self.port = '80'
        self.pt_tunnel_max_bw_auto = True
        self.pt_tunnel_max_bw = 4000
        self.ol = None
        self.nepk = None
        self.reclassify = True
        self.ha_subnet = (lab_credentials.get('ip_2853') + '/24')
        self.third_tunnel_name = ["ThirdParty_Zscaler_MPLS1_Primary_Z1", "ThirdParty_Zscaler_MPLS1_Primary_Z2",
                                  "ThirdParty_Zscaler_LTE_Primary_Z1", "ThirdParty_Zscaler_LTE_Primary_Z2"]
        if "app_location" in self.drive_data.data:
            self.app_location = self.drive_data["app_location"]
        self.zscaler_interface_labels = ['3', '1']
        self.zscaler_local_ips = []
        self.domain_name = self.drive_data['domain_name'][0]
        self.guest_wifi = self.drive_data['sub_location_names'][0]
        self.server = self.drive_data['sub_location_names'][1]
        self.other = self.drive_data['sub_location_names'][2]
        self.ecv1_lan_subnet = self.drive_data['lan_subnets'][0]
        self.ecv2_lan_subnet = self.drive_data['lan_subnets'][1]
        self.ecv3_lan_subnet = self.drive_data['lan_subnets'][0]
        self.ecv1_lan2_subnet = self.drive_data['lan_subnets'][2]
        self.ecv2_lan2_subnet = self.drive_data['lan_subnets'][3]
        self.ecv3_lan2_subnet = self.drive_data['lan_subnets'][4]
        self.zscalerSubLocationRestoration = False
        self.mpls1_id = self.drive_data['label_id'][0]
        self.voice_id = self.drive_data['label_id'][1]
        self.data_id = self.drive_data['label_id'][2]
        self.store_id = self.drive_data['label_id'][3]
        self.deleteTunnel()

        # IPSec tunnel data for configuration
        self.ike_auth_data = self.drive_data['ike_auth']
        self.ike_encryption_data = self.drive_data['ike_encryption']
        self.ike_dh_data = self.drive_data['ike_dh']
        self.ike_lifetime_data = self.drive_data['ike_lifetime']
        self.ike_dpd_delay_data = self.drive_data['ike_dpd_delay']
        self.ike_dpd_retry_data = self.drive_data['ike_dpd_retry']
        self.ike_identifier_type_data = self.drive_data['ike_identifier_type']
        self.ike_mode_data = self.drive_data['ike_mode']
        self.ipsec_auth_data = self.drive_data['ipsec_auth']
        self.ipsec_encryption_data = self.drive_data['ipsec_encryption']
        self.ipsec_replay_data = self.drive_data['ipsec_replay']
        self.ipsec_lifetime_data = self.drive_data['ipsec_lifetime']
        self.ipsec_lifebytes_data = self.drive_data['ipsec_lifebytes']
        self.ipsec_pfs_data = self.drive_data['ipsec_pfs']

        self.ike_preshared_key = self.preshared_key  # <redacted>
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[2]  # aes256
        self.ike_dh = self.ike_dh_data[0]  # 2
        self.ike_lifetime = self.ike_lifetime_data[0]  # 1440
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  # 300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  # 5
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_identifier_local = None
        self.ike_identifier_remote = None
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[1]  # aes256
        self.ipsec_pfs_enable = False
        self.ipsec_pfs = self.ipsec_pfs_data[0]  # 14
        self.ipsec_replay = self.ipsec_replay_data[0]  # 1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0]  # 480
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[0]  # 0

        if "zscaler_subscription" in self.drive_data.data:
            self.zscaler_subscription = self.drive_data["zscaler_subscription"]
            self.zscaler_cloud =  self.zscaler_subscription[0]
            self.zscaler_username = self.zscaler_subscription[1]
            self.zscaler_password = self.zscaler_subscription[2]
            self.zscaler_partnerkey = self.zscaler_subscription[3]
            self.zscaler_domain = self.zscaler_subscription[4]
            self.zscaler_polling_interval = self.zscaler_subscription[5]

        self.beyond819 = compareApplianceVersion(self.spsessions[0], '8.1.9')
        self.beyond820 = compareApplianceVersion(self.spsessions[0], '8.2.0')
        self.beyond830 = compareApplianceVersion(self.spsessions[0], '8.3.0')
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        self.beyond0000 = compareApplianceVersion(self.spsessions[0], ('0.0.0.0'))

        if self.beyond820:
            self.route_priority = '20001'

        self.configVRRP()

        self.init()

        self.ike_identifier_remote = self.remote_ip
        if self.remote_ip == self.drive_data['forcepoint_remote_ip']:
            self.ike_preshared_key = lab_credentials.get('ipsec_psk')
            if self.beyond820 and self.ike_version == '1':
                self.ike_identifier_remote = [""]
            else:
                self.ike_identifier_remote = ["vpn-proxy.websense.net"]
        elif self.remote_ip == self.drive_data['mcafee_remote_ip']:
            self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        elif self.remote_ip == self.drive_data['paloalto_remote_ip']:
            self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        elif self.remote_ip == self.drive_data['symantec_remote_ip']:
            self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        elif self.remote_ip == self.drive_data['netskope_remote_ip']:
            self.ike_preshared_key = lab_credentials.get('ipsec_psk')
            self.ike_identifier_local = self.ike_identifier if isinstance(self.ike_identifier, list) else self.ike_identifier.split()
            self.ike_identifier_remote = self.remote_ip
        else:
            self.ike_preshared_key = lab_credentials.get('ipsec_psk')

    def systemVxoa3rdPartyIpsecTemp(self):
        self.pt_tunnel = self.drive_data['pt_tunnel'][:1]
        self.before()

        self.changeDeployment()

        self.createPtTunnel()
        self.verifyTunnelUp()

        self.addRoutePolicy()

        self.runFlowTest()

        self.after()

    def systemVxoa3rdPartyTcpmssTemp(self):
        self.before()
        self.pt_tunnel = self.drive_data['pt_tunnel'][:1]

        self.createPtTunnel()
        self.verifyTunnelUp()
        self.configMaxTcpMss(self.tcpmss)

        for times in range(3):
            self.startTcpdump()
            # self.runFlowTest()
            for i in range(8):
                self.step.genStep("Flow Test: run #%s." % (i + 1))
                self.sendFlows()
                time.sleep(15)  # After 8.3.0 need more time wait tcpdump
                flag = self.verifyFlowDetail(sp_index=0)
                if flag:
                    self.verifyFlowsBw()
                    self.abortFlows(sp_index=0)
                    break
                self.abortFlows(sp_index=0)
                # Try once by flapping tunnel
                if i==6:
                    self.adminDownTunnel(self.pt_tunnel[0], True)
                    time.sleep(5)
                    self.adminDownTunnel(self.pt_tunnel[0], False)
                    time.sleep(10)
                    self.verifyTunnelUp()
                self.step.genInfo("Sleep 10 seconds.")
                time.sleep(10)
            self.step.genStep("All flow details are expected: %s." % flag)
            assert_true(flag)
            if self.abortTcpdump():
                break

        self.verifyTcpmss()

        self.after()

    def systemVxoa3rdPartyIpsecResetReclassifyTemp(self):
        self.route_lan_routing = ''
        self.port = "5001"

        self.before()

        self.createPtTunnel()
        self.verifyTunnelUp()

        self.route_wan_routing = self.pt_tunnel[0]
        self.runFlowTest()
        self.sendFlows()

        self.addRoutePolicyForAnotherPtTunnel()

        self.step.genStep("%s the traffic." % ("Re-classify" if self.reclassify else "Reset"))
        appliancePostBySp(RestURL.FLOW_RECLASSIFICATION if self.reclassify else RestURL.FLOW_RESET, {"spIds": []},
                          self.sps[0])
        """
        if self.port != '5001':
            # Tcp traffic will be terminated after resetting/reclassifying, so re-sending tcp traffic is needed.
            self.abortFlows()
            self.step.genInfo("Sleep 10 seconds.")
            time.sleep(10)
            self.sendFlows()
        """
        self.abortFlows()
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)
        self.sendFlows()
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)
        self.route_priority = '10'
        self.route_wan_routing = self.pt_tunnel[1]
        assert_true(self.verifyFlowDetail())

    def systemVxoa3rdPartyIpsecFailoverTemp(self):
        """
        https://jira.example.com/browse/VXOA-44991

        There are a few exceptions in place where policy relookup will not happen. Here are the comments from the code:

        // Ignore the following
        // - internet flows
        // - TCP accelerated flows for now. Thats Phase II
        // - flows if IPID auto-opt is done
        """

        self.route_lan_routing = ''
        self.port = "5001"

        self.before()

        self.createPtTunnel()
        self.verifyTunnelUp()

        self.route_wan_routing = self.pt_tunnel[0]
        self.runFlowTest()
        time.sleep(10)
        self.sendFlows()

        self.adminDownTunnel(self.pt_tunnel[0], True)
        assert_false(self.tun_cli.verifyTunnelUp(self.spsessions[0], self.pt_tunnel[0], loops=2, interval=5))
        # Commenting following block of code as flow reclassification is not happening
        # Please check comments of VXOA-59006
        #if self.port == '5001':
        #    appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, self.sps[0])
        #    time.sleep(3)
        #else:
        #    self.abortFlows()
        #    self.sendFlows()
        self.route_priority = None
        self.route_wan_routing = self.pt_tunnel[1]
        assert_true(self.verifyFlowDetail())

        self.adminDownTunnel(self.pt_tunnel[0], False)
        assert_true(self.tun_cli.verifyTunnelUp(self.spsessions[0], self.pt_tunnel[0]))
        # Commenting following block of code as flow reclassification is not happening
        # Please check comments of VXOA-59006
        #if self.port == '5001':
        #    appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, self.sps[0])
        #    time.sleep(3)
        #else:
        #    self.abortFlows()
        #    self.sendFlows()
        #self.route_wan_routing = self.pt_tunnel[0]
        self.route_wan_routing = self.pt_tunnel[1]
        assert_true(self.verifyFlowDetail())

        self.abortFlows()
        self.step.genStep("Verify that new flows will use primary tunnel")
        self.sendFlows()
        self.route_wan_routing = self.pt_tunnel[0]
        assert_true(self.verifyFlowDetail())

        self.after()

    def systemVxoa3rdPartyIpsecInternalHairpinTemp(self):
        self.before()

        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()

        self.pt_tunnel = self.drive_data['pt_tunnel'][:1]
        self.route_priority = '20000'
        self.beyond_87 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '8.7')
        if self.beyond_87:
            # Set hub
            self.step.genStep("Restore all appliances to Role Mesh.")
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.sp_id,
                               {"id": self.sp_id, "networkRole": 0})
            self.step.genStep("Set appliance %s to Role Hub." % self.sp_id)
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.sp_id,
                               {"id": self.sp_id, "networkRole": 1})

        self.enableInternalHairpin()
        self.disableEnforceOverlay()
        self.applyOverlay()
        self.createPtTunnel()
        logging.info("Wait for 30 seconds before checking tunnel status")
        time.sleep(30)
        self.verifyTunnelsUpCount([self.spsessions[0]], 3)
        self.addSubnets()
        logging.info("Wait 120 seconds for subnet sharing to complete and also for 3rd-party ipsec tunnel to be stable")
        time.sleep(120)

        for i in range(5):
            self.sendFlows()
            self.route_wan_routing = "to_%s_%s" % (self.sps[1]['name'], self.ol_name)
            self.route_lan_routing = 'HAIRPIN1'
            self.route_internet_flow = ''
            self.updateHairpin1Para()
            result1 = self.verifyFlowDetail(count=2, index=0)
            self.route_wan_routing = self.pt_tunnel[0]
            self.route_lan_routing = 'HAIRPIN2'
            self.route_internet_flow = 'Yes'
            self.updateHairpin2Para()
            result2 = self.verifyFlowDetail(count=2, index=1)
            self.abortFlows()
            time.sleep(2)
            self.spsessions[0].execute("active-flows reset all")
            time.sleep(2)
            if result1 and result2:
                break
        assert_true(result1 and result2, "Flow details not as expected")
        self.after()

    def systemVxoa3rdPartyIpsecEdgeHATemp(self):
        if self.beyond820:
            self.route_priority = '20002'
        else:
            self.route_priority = '20001'
        self.vrrp_priority_orig = 12
        self.vrrp_priority_change = 180
        self.ecv1_ne, self.ecv3_ne = self.getApplianceID()
        self.sps = [ApMgmGlobals.getApplianceByIndex('1'), ApMgmGlobals.getApplianceByIndex('3')]
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.setupHA()
        self.verifyTunnelForHA()

        # ECV1 acts as VRRP master originally
        self.createAllTunnels()

        self.route_wan_routing = self.ecv1_ipsec_tunnels[0]
        self.runFlowTest()

        self.adminDownTunnel(self.ecv1_ipsec_tunnels[0])
        self.route_wan_routing = self.ecv1_ipsec_tunnels[1]
        self.runFlowTest()

        # Switch ECV3 to VRRP master
        assert_true(self.changeVRRPPriority(priority=self.vrrp_priority_change, role='master', sp_index=1))

        self.route_wan_routing = self.ecv3_ipsec_tunnels[0]
        self.runFlowTest(sp_index=1)

        self.adminDownTunnel(self.ecv3_ipsec_tunnels[0], sp_index=1)
        self.route_wan_routing = self.ecv3_ipsec_tunnels[1]
        self.runFlowTest(sp_index=1)

    def systemVxoa3rdPartyIpsecZscalerSubLocationTemp(self):
        self.zscalerSubLocationRestoration = True
        self.orchestrateGatewayOptions(enable=True)
        self.addSubLocations(self.sub_locations)
        self.verifySubLocationDeployed()

    def set_geo_location_for_appliances(self):
        self.step.genInfo("Setting Geo Location For Appliances on GMS")
        for app in self.sps:
            #nepk = self.getApplianceID(app['name'])
            nepk = self.gms_rest.getAppliancesNepk(app['name'])
            data = {"wx": -1,
                    "wy": -1,
                    "latitude": 37.56425094604492,
                    "longitude": -121.63404083251953
                    }
            postGmsRestSession("gms/grNode/forNePk?nePk=%s" % nepk, data)

    def associate_appliance_to_zscaler(self, appliance_name_list=None, remove_all=False):
        nepk_list = []
        association_list = []
        if remove_all == False:
            if appliance_name_list is None:
                appliance_name_list = [sp['name'] for sp in self.sps]
            for appl_name in appliance_name_list:
                nepk = self.gms_rest.getAppliancesNepk(appl_name)
                nepk_list.append(str(nepk))
                self.step.genInfo("nepk_list is %s" % nepk_list)
                association_list.append({"nePk":str(nepk), "priority":1})
            data = {"enabled": association_list}
        else:
            data = {'enabled': []}
        self.step.genInfo(data)
        ret = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ASSOCIATION, data)
        self.step.genInfo(ret)
        time.sleep(120)
        self.step.genInfo("Appliance Successfully associated with / removed from Zscaler")

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.restore()
            self.restoreZscalerSubLocation()
            self.abortFlows()
            clearAllTgInfos([self.tg])
            self.deleteTunnel()
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
