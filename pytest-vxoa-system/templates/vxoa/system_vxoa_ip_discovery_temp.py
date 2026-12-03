import time
import lab_credentials

from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import boto3

class SystemVxoaIpDiscoveryTemp(SystemVxoaVRFTemp):
    """
    Steps of this template:
    author: mchavda
    """

    # Overload the 'init' method to initialize or change variable
    def init(self):
        self.interval = None
        self.default_prio = None
        self.flow_count = None
        self.flow_index = 0
        self.ol_id = None
        self.route_policy = False
        self.hub_site = False

    # Overload the 'after' method for some special cases
    def after(self):
        pass

    # Overload the 'before' method for some special cases
    def before(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.spssession1 = boto3.session.Session(
            aws_access_key_id=self.drive_data['access_key'][0],
            aws_secret_access_key=self.drive_data['secret_key'][0],
            region_name=self.drive_data['region_name'][0])

        self.spssession2 = boto3.session.Session(
            aws_access_key_id=self.drive_data['access_key'][0],
            aws_secret_access_key=self.drive_data['secret_key'][0],
            region_name=self.drive_data['region_name'][1])

        self.ec2client1 = self.spssession1.client('ec2')
        self.ec2client2 = self.spssession2.client('ec2')
        self.ec2clients = [self.ec2client1, self.ec2client2]

        #self.sqa3_ecva_key = self.tb_params[self.drive_data["appliance_key_name"][0]]
        #self.sqa3_ecvb_key = self.tb_params[self.drive_data["appliance_key_name"][1]]
        #self.tga = createSpecificTgInfos(["sqa3-aws-tga1"], ssh_private_key=self.sqa3_ecva_key)
        #self.tgb = createSpecificTgInfos(["sqa3-aws-tgb1"], ssh_private_key=self.sqa3_ecvb_key)
        #self.tgses = [self.tga[0], self.tgb[0]]
        #self.tg1_eth1_ip = self.tb_params['TG1_DPIP']
        #self.tg2_eth1_ip = self.tb_params['TG2_DPIP']
        self.gmsrest = GmsRest()
        self.netpk1 = self.gmsrest.getAppliancesNepk(self.drive_data["appliance_name"][0])
        self.netpk2 = self.gmsrest.getAppliancesNepk(self.drive_data["appliance_name"][1])
        self.netpks = [self.netpk1, self.netpk2]
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        #self.spsessions1 = ApplianceSession(self.sps[0], ssh_private_key=self.sqa3_ecva_key)
        #self.spsessions2 = ApplianceSession(self.sps[1], ssh_private_key=self.sqa3_ecvb_key)
        #self.spsessions = [self.spsessions1, self.spsessions2]
        self.sp_rest = RestURL()

        self.portal_host = self.tb_params['PORTAL_HOST']
        self.portal_host_alt = self.drive_data['portal_host_invalid'][0]
        self.port = "0"

        self.sqa3_ecva_wan0 = self.drive_data['sqa3_ecva_wan_address'][0]
        self.sqa3_ecva_wan3 = self.drive_data['sqa3_ecva_wan_address'][1]
        self.sqa3_ecva_wan15 = self.drive_data['sqa3_ecva_wan_address'][2]

        self.sqa3_ecvb_wan0 = self.drive_data['sqa3_ecvb_wan_address'][0]
        self.sqa3_ecvb_wan3 = self.drive_data['sqa3_ecvb_wan_address'][1]
        self.sqa3_ecvb_wan15 = self.drive_data['sqa3_ecvb_wan_address'][2]

        self.sqa3_wan0 = self.drive_data['sqa3_wan_interfaces'][0]
        self.sqa3_wan3 = self.drive_data['sqa3_wan_interfaces'][1]
        self.sqa3_wan15 = self.drive_data['sqa3_wan_interfaces'][2]

        self.sqa3_ecva_wan0_ip = self.drive_data["ecva-wan-ip"][0]
        self.sqa3_ecva_wan3_ip = self.drive_data["ecva-wan-ip"][1]
        self.sqa3_ecva_wan15_ip = self.drive_data["ecva-wan-ip"][2]
        self.sqa3_ecvb_wan0_ip = self.drive_data["ecvb-wan-ip"][0]
        self.sqa3_ecvb_wan3_ip = self.drive_data["ecvb-wan-ip"][1]
        self.sqa3_ecvb_wan15_ip = self.drive_data["ecvb-wan-ip"][2]

        self.sqa3_ecva_wan0_ip_nexthop = self.drive_data["ecva-wan-ip-nexthop"][0]
        self.sqa3_ecva_wan3_ip_nexthop = self.drive_data["ecva-wan-ip-nexthop"][1]
        self.sqa3_ecva_wan15_ip_nexthop = self.drive_data["ecva-wan-ip-nexthop"][2]

        self.wan_interfaces = [i.split('-')[-1] for i in self.drive_data['sqa3_wan_interfaces']]

        self.BIO1 = self.drive_data["BIO"][0]
        self.BIO2 = self.drive_data["BIO"][1]
        self.BIO3 = self.drive_data["BIO"][2]
        self.BIO4 = self.drive_data["BIO"][3]
        self.BIO5 = self.drive_data["BIO"][4]
        self.BIO6 = self.drive_data["BIO"][5]

        #self.sps_ids = []
        self.port = self.drive_data["ports"][0]
        self.wan_labels_id = self.get_label_id()
        self.MPLS1 = self.wan_labels_id[self.drive_data['all_wan_labels'][0]]
        self.MPLS2 = self.wan_labels_id[self.drive_data['all_wan_labels'][1]]
        self.INET1 = self.wan_labels_id[self.drive_data['all_wan_labels'][2]]
        self.INET2 = self.wan_labels_id[self.drive_data['all_wan_labels'][3]]
        self.LTE = self.wan_labels_id[self.drive_data['all_wan_labels'][4]]


        self.init()

    def tunnel_setting_ipsec_udp(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        if manager_data['settings'] == None:
            self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
            manager_data['enable'] = False
            manager_data['overwriteExistingTunnels'] = True
            manager_data['tunnelMode'] = "ipsec"
            manager_data['settings'] = {}
            setting = {
                "jitter": 0,
                "autoMtu": True,
                "dpdDelay": 300,
                "udpFlows": 256,
                "pfsgroup": "14",
                "lifetime": 360,
                "ipsecAntiReplayWindow": "1024",
                "udpDestinationPort": 4163,
                "ikeAuthenticationAlgorithm": "sha1",
                "dpdRetry": 5,
                "latency": 0,
                "selectedFastfail": 1,
                "autoMaxBandwidthEnabled": True,
                "authenticationAlgorithm": "sha1",
                "idStr": "",
                "dhgroup": "14",
                "fastfailWaitRtt": 5,
                "lossVal": 0,
                "dscp": "be",
                "selectedFec": "disable",
                "pfs": True,
                "ikeEncryptionAlgorithm": "default",
                "fecMinRatio": 0,
                "idType": "address",
                "lifebytes": 0,
                "admin": "up",
                "encryptionAlgorithm": "",
                "fecMaxRatio": 10,
                "mtu": 1600,
                "exchangeMode": "main",
                "mode": "ipsec_udp",
                "ikeLifetime": 360,
                "retryCount": 30,
                "fastfailWaitBase": 150,
                "reorderWait": 100
            }
            for i in range(1, 4):
                manager_data['settings'][str(i)] = setting
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
            manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data["overwriteExistingTunnels"] = True
        manager_data['settings']['1']['mode'] = "ipsec_udp"
        manager_data['settings']['2']['mode'] = "ipsec_udp"
        manager_data['settings']['3']['mode'] = "ipsec_udp"
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def get_addresses(self, appliance):
        """
        Get info of all elastic ips in current appliance region

        appliance: index number of self.sp_name
        Type: int
        """
        res = self.ec2clients[appliance].describe_addresses()
        return res

    def get_address(self, appliance, address):
        """
        Get info of specific elastic ip in current appliance region

        appliance: index number of self.sp_name
        Type: int
        address: Tag of the elastic ip address
        Type: string
        """
        res = self.get_addresses(appliance)
        for address_info in res['Addresses']:
            if address_info.get('Tags'):
                for tag in address_info['Tags']:
                    if tag['Value'] == address:
                        return address_info
        return None

    def get_network_interfaces(self, appliance):
        """
        Get info of all interfaces in current appliance region

        appliance: index number of self.sp_name
        Type: int
        """
        return self.ec2clients[appliance].describe_network_interfaces()

    def get_network_interface(self, appliance, interface_name):
        """
        Get info of specific interface in current appliance region

        appliance: index number of self.sp_name
        Type: int
        interface name: name of the interface address
        Type: string
        """
        res = self.get_network_interfaces(appliance)
        for i in res['NetworkInterfaces']:
            for j in i['TagSet']:
                if j['Value'] == interface_name:
                    return i
        return None

    def disassociate_address(self, appliance, association_id=None, address=None):
        if association_id is None and address is None:
            self.step.genInfo("association id or address is mandatory")
        else:
            if association_id is None:
                association_id = self.get_address(appliance, address)['AssociationId']
            res = self.ec2clients[appliance].disassociate_address(AssociationId=association_id)
            return res

    def associate_address(self, appliance, interface_name, allocation_id=None, address=None,
                          allow_reassociation=False):
        if allocation_id is None and address is None:
            self.step.genInfo("association id or address is mandatory")
        else:
            interface = self.get_network_interface(appliance, interface_name)
            if allocation_id is None:
                allocation_id = self.get_address(appliance, address)['AllocationId']
            return self.ec2clients[appliance].associate_address(
                NetworkInterfaceId=interface['NetworkInterfaceId'],
                AllocationId=allocation_id,
                AllowReassociation=allow_reassociation)

    def allocate_address(self, appliance, domain='vpc'):
        allocation = self.ec2clients[appliance].allocate_address(Domain=domain)
        #response = ec2.associate_address(AllocationId=allocation['AllocationId'], InstanceId='INSTANCE_ID')
        return allocation

    def release_address(self, appliance, allocation_id):
        response = self.ec2clients[appliance].release_address(AllocationId=allocation_id)

    def allocateAndAssociateElasticIp(self, appliance, interface_name, address):
        allocation = self.allocate_address(appliance)
        self.step.genInfo(allocation['PublicIp'])
        association = self.associate_address(appliance, interface_name, allocation['AllocationId'])
        return allocation, association

    def disassociateAndReleaseElasticIp(self, appliance, association_id, allocation_id):
        self.disassociate_address(appliance, association_id)
        self.release_address(appliance, allocation_id)

    def applianceOperationConfig(self, primaryIp, sp):
        # Input orchestrator ip as host and right port in Ecorg Cloud Portal page of appliance
        self.step.genInfo("Host : %s" % (primaryIp))
        # "primaryIp": "<redacted-ip>","primaryPort": 443,"helpEnabled": false
        json_data = {}
        json_data[u'primaryIp'] = primaryIp
        json_data[u'primaryPort'] = self.port
        json_data[u'helpEnabled'] = 'false'
        resp = appliancePostBySp(RestURL.SPPORTAL_CONFIG, json_data, sp=sp)

    def verifyFlowDetail(self, src_ip=None, dst_ip=None, sp=None, port=None, portal=None, multiple_details=False, expected_flow_details=None, section='General', sub_section=None, flow_field=None, value=None):
        """
        Verify flow detail for specific flows
        if multiple_details is True, user has to provide details in following format (example)
        expected_flow_details = [
                                {'section' : 'General',
                                 'sub_section' : 'Segments',
                                 'flow_field' : 'Source Segment',
                                 'value' : 'red'
                                },
                                {'section' : 'NAT',
                                 'sub_section' : 'LAN SNAT',
                                 'flow_field' : 'NAT IP',
                                 'value' : '<redacted-ip>'
                                }]
        """
        self.step.genStep("Verifying Flow Detail for specific flow on %s" % sp['name'])
        self.step.genInfo("Verifying flows are generated(src: %s, dst:%s, ports: %s)." % (src_ip, portal, port))
        for i in range(7):
            flows_rest_all = applianceGetBySp(RestURL.FLOWS_ACTIVE_LAST5M, sp)
            flows_rest = flows_rest_all['flows']
            self.flows = list(filter(lambda x: port in [str(x[10]), str(x[17])] and src_ip in x[9] and portal in x[45], flows_rest))
            if len(self.flows) > 0:
                break
            time.sleep(10)
        return self.flows

    def verifyFlowSpecificDetails(self, src_ip=None, dst_ip=None, sp=None, port=None, portal=None, multiple_details=False, expected_flow_details=None, section='General', sub_section=None, flow_field=None, value=None):
        flow_detail = self.getFlowDetailRest(str(port), self.flow_index, src_ip=src_ip, dst_ip=dst_ip, portal=portal, sp=sp)
        if multiple_details:
            assert expected_flow_details is not None, "A list of flow details(dictionary) expected"
            for details in expected_flow_details:
                act_details = flow_detail[details['section']]
                if act_details[details['sub_section']][details['flow_field']] == details['value']:
                    self.step.genInfo("{0}: flow Detail for specific flow found".format(details['value']))
                else:
                    self.step.genInfo("Following flow Detail for specific flow not found")
                    self.step.genInfo(str(details))
                    return False
            return flow_detail
        else:
            assert port is not None, "Please provide valid port"
            assert sub_section is not None, "Please provide valid sub_section"
            assert flow_field is not None, "Please provide valid flow_field"
            assert value is not None, "Please provide valid value to be verified"
            act_details = flow_detail[section]
            if act_details[sub_section][flow_field] == value:
                self.step.genInfo("Required flow Detail for specific flow found")
                return True
            else:
                self.step.genInfo("Required flow Detail for specific flow not found")
                return False

    def getFlowDetailRest(self, port=None, index=0, src_ip=None, dst_ip=None, portal=None, sp=None):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        assert port is not None, "Please provide valid port"
        self.step.genInfo("Fetching flow details(src: %s, dst: %s, port: %s)." % (src_ip, portal, port))
        details = {}
        # fetching flow with flow id and seq id
        for flow in self.flows:
            self.raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
            if self.raw_info[0]['General']['Stats'][14]['Active'] == 'Yes':
                break
        self.step.genInfo(self.raw_info[0]['General']['Stats'][14]['Active'])
        for info in self.raw_info:
            for tab in info.keys():
                tab = str(tab).strip()
                details[tab] = {}
                for sec in info[tab].keys():
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in dtl.keys():
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        #self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def createRoutePolicies(self, add=True):
        """
        Create 2000 route policies starting from rule 25010 or delete all route policies
        :param add: True/False, means add or delete
        :return:
        """
        self.step.genStep("%s route policies." % ("Create" if add else "Delete"))
        for j in range(len(self.sps)):
            if add:
                data = {"data": {"map1": {"prio": {"10": {"comment": "","set": {"0": {"down_action": "pass-through","auto_overlay": 0,"drop_ena": False,"auto_ena": True,"passthru_ena": False,"passthru_shape_ena": True,"tun_pri": "","peer": "","auto_mod": "default","auto_prefif": "none"}},"match": {"0": {"either_dns": lab_credentials.get('portal_host')}}}},"options": {"activeMap": "map1","selectedMap": "map1","merge": False,"templateApply": False}}}}
                appliancePostBySp(RestURL.ROUTE_MAPS, data, self.sps[j])
            else:
                data = {"data": {"map1": {"prio": {"65535": {"comment": "","set": {"0": {"down_action": "pass-through","auto_overlay": 0,"drop_ena": False,"auto_ena": True,"passthru_ena": False,"passthru_shape_ena": True,"tun_pri": "","peer": "","auto_mod": "default","auto_prefif": "none"}},"match": {"0": {"acl": ""}}}}}},"options": {"activeMap": "map1","selectedMap": "map1","merge": False,"templateApply": False}}
                appliancePostBySp(RestURL.ROUTE_MAPS, data, self.sps[j])
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
        return True

    def createBIO(self, BIOdetail):
        self.step.genStep("Creating overlays")
        self.ol_id = self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")

    def getBuiltInPolicy(self):
        result = {}
        for np in self.netpks:
            appliance_rest_data = getGmsRestSession(GmsRestURL.BUILT_IN_POLICY % np)
            result[np]= list((filter(lambda x: 'portal' in x['comment'] and '65508' in x['priority'], appliance_rest_data['entries'])))
        return result

    def applyOverlayWithHub(self):
        self.step.genStep("Apply BIO with Hub configuration on appliance")
        self.beyond_87 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '8.7')
        if self.beyond_87:
            # remove hub and apply mesh
            self.step.genStep("Restore all appliances to Role Mesh.")
            map(lambda id: postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % id, {"id": id, "networkRole": 0}), self.netpks)
            # set hub
            self.step.genStep("Set appliance %s to Role Hub." % self.netpks[0])
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.netpks[0], {"id": self.netpks[0], "networkRole": 1})
            self.hub_site = True
        self.gmsrest.addApplyOverlays(nepk=self.netpks, overlayid=self.ol_id)

    def enableNATFlagUnderDeployment(self, sps, nat1='', nat2='', nat3=''):
        self.step.genStep("Under deployment page change NAT setting for wan interfaces on appliance")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        self.old_rest1= copy.deepcopy(old_rest1)
        old_rest1['modeIfs'][3]['applianceIPs'][0]['behindNAT'] = nat1
        old_rest1['modeIfs'][4]['applianceIPs'][0]['behindNAT'] = nat2
        old_rest1['modeIfs'][5]['applianceIPs'][0]['behindNAT'] = nat3
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, sps)

    def enableDhcpUnderDeployment(self, sps, ip, mask, wanNexthop, dhcp, intf_mode='dhcpv4', behind_nat="auto"):
        self.step.genStep("Under deployment page config DHCP for wan interfaces on appliance")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        self.old_rest1= copy.deepcopy(old_rest1)
        old_rest1['modeIfs'][3]['applianceIPs'][0]['ip'] = ip
        old_rest1['modeIfs'][3]['applianceIPs'][0]['mask'] = mask
        old_rest1['modeIfs'][3]['applianceIPs'][0]['wanNexthop'] = wanNexthop
        old_rest1['modeIfs'][3]['applianceIPs'][0]['dhcp'] = dhcp
        old_rest1['modeIfs'][3]['applianceIPs'][0]['intf_mode'] = intf_mode
        old_rest1['modeIfs'][3]['applianceIPs'][0]['version'] = 4
        old_rest1['modeIfs'][3]['applianceIPs'][0]['behindNAT'] = behind_nat
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, sps)

    def getSpWanPublicIp(self, sp):
        self.step.genStep("verify the public ips for wan interfaces on appliance")
        sp1_wan_public_ip = {}
        if_info = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)['ifInfo']
        for ifc in if_info:
            sp1_wan_public_ip[ifc['ifname']] = ifc['publicIp']
        return sp1_wan_public_ip

    def waitForPublicIpDiscovery(self, sp, interface, public_ip):
        for i in range(40):
            public_ips = self.getSpWanPublicIp(sp)
            if public_ips[interface] == public_ip:
                wan0_public_ip = public_ips[interface]
                break
            else:
                time.sleep(10)
        return wan0_public_ip

    def checkFlowDetails(self, sp, src_ip, portal, expected_flow, port=None, multiple_details=True):
        if port is None:
            port = self.port
        result = self.verifyFlowDetail(src_ip=src_ip, portal=portal, port=port,
                                           sp=sp, multiple_details=multiple_details,
                                           expected_flow_details=expected_flow)
        if result:
            self.step.genInfo("flow detected")
            flag = self.verifyFlowSpecificDetails(src_ip=src_ip, portal=portal, port=port, sp=sp,
                                           multiple_details=True, expected_flow_details=expected_flow)
            if flag:
                self.step.genInfo("Active flow detected on wan interface")
        return result

    def addLabel(self, lan_label=None, wan_label=None):
        self.step.genInfo("Configure label on GMS")
        self.step.genInfo("update lan labels: {}".format(lan_label))
        self.step.genInfo("update wan labels: {}".format(wan_label))
        data = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        if lan_label:
            data["lan"].update(lan_label)
        elif wan_label:
            wan_label_ids = [id for id in data['wan']]
            wan_label_list = [data['wan'][i]["name"] for i in wan_label_ids]
            new_wan_labe_id = [i for i in wan_label]
            if wan_label[new_wan_labe_id[0]]["name"] not in wan_label_list:
                data["wan"].update(wan_label)
                self.step.genInfo("Wan label {} added".format(wan_label[new_wan_labe_id[0]]["name"]))
            else:
                self.step.genInfo("{} Label already present".format(wan_label[new_wan_labe_id[0]]["name"]))
        self.step.genInfo(data)
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        time.sleep(20)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            self.gmsrest.removeApplyOverlay()
            self.enableNATFlagUnderDeployment(self.sps[0], nat1='auto', nat2='auto', nat3='auto')
            if self.route_policy:
                self.createRoutePolicies(add=False)
            if self.ol_id:
                # delete overlay
                self.gmsrest.delOverlays(self.ol_id)
            # remove hub and apply mesh to appliances
            if self.hub_site:
                map(lambda id: postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % id, {"id": id, "networkRole": 0}), self.netpks)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)