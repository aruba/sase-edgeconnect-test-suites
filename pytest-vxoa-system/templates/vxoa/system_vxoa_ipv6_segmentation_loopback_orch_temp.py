from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import time
import ipaddress
import re

class SystemVxoaIPv6SegmentationLoopbackOrchTemp(SystemVxoaVRFTemp):
    """
    This is a generic VRF template to configure common methods used by all testcases of ipv6 loopback orchestration.
    author: ddaneswari.
    """
    def setUp(self):
        self.config = {}
        self.vrf_init()
        self.tgs = self.drive_data['tgs']
        self.tgs_info = createSpecificTgInfos(self.tgs, 'full')
        self.tga = self.tgs_info[0]
        self.tgb = self.tgs_info[1]
        self.tga_v6_ip = self.tb_params["TGA1-ETH1-V6"]
        self.tga_v4_ip = self.tb_params["TGA1-ETH1"]
        self.tgb_v6_ip = self.tb_params["TGB1-ETH1-V6"]
        self.tgb_v4_ip = self.tb_params["TGB1-ETH1"]
        self.loopback_pool_nws_ipv6 = self.drive_data["ipv6_loopback_pool"]
        self.loopback_pool_nws_ipv4 = self.drive_data["ipv4_loopback_pool"]
        self.regions = self.drive_data["app_regions"]
        self.mask_ipv6 = 64
        self.verify_mask_ipv6 = 128 #for ipv6 64 it should be 128 GMS-31017
        self.mask_ipv4 = 24
        self.verify_mask_ipv4 = 32
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.nepks = {}
        for sp in self.sps:
            self.nepks[sp['name']] = self.getApplianceID(sp['name'])

        self.host = GmsTestGlobals.getGMSHost()['mgmt_addr']
        gms_appliances_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.appliance_a = ApMgmGlobals.getApplianceByIndex('A')
        app_rest_a = [x for x in gms_appliances_rest if x['hostName'].upper() == self.appliance_a['name'].upper()][0]
        self.group = app_rest_a['groupId']

        appliance_register = applianceGet(RestURL.SPPORTAL_REGISTER,other_app = 'no')
        acount = appliance_register['account']
        acount_key = appliance_register['accountKey']
        self.portal_post_data = {
                         "accountKey": acount_key,
                         "account": acount,
                         "group": "Unassigned",
                         "site": "Unassigned"
                            }

        self.segment_ids = []
        self.zone_ids = []
        self.label_ids = []
        self.region_ids = []
        self.region_ids_d = {}
        self.mgr_monitor = "MGR_ip-monitor_14"
        self.opr_monitor = "OPR_ip-monitor_15"
        self.up_action = "def-alarm"
        self.dn_action = "alarm"
        self.init() #test specific init

    def init(self):
        #test case init will execute
        pass

    def get_segment_id(self, segment='Default'):
        """
        This method is used to get the segment id for a given segment name
        """
        segments = self.get_segments(detail=True)
        for seg in segments:
            if seg['name'] == segment:
                return seg['id']

    def get_label_ids(self, labels=None):
        '''
        This method is used to get the label ids for label names
        :param labels: list of label names
        :return: list of label ids
        '''
        int_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        lan_labels = int_labels["lan"]
        wan_labels = int_labels["wan"]
        label_ids = []
        for label in labels:
            for label_id, label_info in list(lan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
            for label_id, label_info in list(wan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
        return label_ids

    def is_ipv6_in_network(self, ipv6_address, ipv6_network):
        """
        Check if an IPv6 address is within a given IPv6 network range.

        :param ipv6_address: The IPv6 address to check (string).
        :param ipv6_network: The IPv6 network range (string, e.g., '<redacted-ip>/32').
        :return: True if the IPv6 address is in the network, False otherwise.
        """
        try:
            self.step.genInfo(f"Checking if IP {ipv6_address} is in network {ipv6_network}")
            ip = ipaddress.IPv6Address(ipv6_address)
            network = ipaddress.IPv6Network(ipv6_network)
            return ip in network
        except ValueError as e:
            print(f"Invalid input: {e}")
            return False

    def is_ipv4_in_network(self, ipv4_address, ipv4_network):
        """
        Check if an IPv4 address is within a given IPv4 network range.

        :param ipv4_address: The IPv4 address to check (string).
        :param ipv4_network: The IPv4 network range (string, e.g., '<redacted-ip>/24').
        :return: True if the IPv4 address is in the network, False otherwise.
        """
        try:
            self.step.genInfo(f"Checking if IP {ipv4_address} is in network {ipv4_network}")
            ip = ipaddress.IPv4Address(ipv4_address)
            network = ipaddress.IPv4Network(ipv4_network, strict=False)
            return ip in network
        except ValueError as e:
            print(f"Invalid input: {e}")
            return False

    def create_loopback_orch(self,loopback_data):
        """
        Method to create loopback orchestration entry
        args: dict of fallowing keys
        zone:
        seg:[]
        label:[]
        region: []
        ipv: ["ipv4"] or ["ipv6"] or ["ipv4","ipv6"] or ["ipv6", ipv6]
        ip_pool: [ipv4_pool/mask] or [ipv6_pool/mask] or [ipv4_pool/mask, ipv6_pool/mask] or [ipv6_pool/mask, ipv6_pool/mask]
        mgmt_ip: true/false
        lb_iface_id: []
        """
        self.step.genStep("Create loop back orchestration entry with the fallowing details\n: %s" % str(loopback_data))
        self.segment_ids = [self.get_segment_id(seg) for seg in loopback_data['seg']]
        self.zone_ids =[self.get_zone_id_vrf(vrf, v_zone) for vrf,v_zone in zip(loopback_data['seg'],loopback_data['zone'])]
        self.label_ids = self.get_label_ids(loopback_data['label'])
        self.region_ids_d = {}
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for data in regions_rest:
            self.region_ids_d[data['regionName']] = str(data['regionId'])
        self.region_ids = [self.region_ids_d[x] for x in loopback_data["region"]]
        seg_region_label_ipv_pool_iface_id_zone = zip(self.segment_ids, self.region_ids, self.label_ids, loopback_data['ipv'], loopback_data['ip_pool'], loopback_data['lb_iface_id'],self.zone_ids)
        post_loopback_data = {}
        iface_count = 0
        if_index=0
        for segment_id,region_id,label_id, ipv, pool, iface_id, zone in seg_region_label_ipv_pool_iface_id_zone:
            iface_id = 20000 + (100 * segment_id) + iface_count #logic behind loback iface index.
            post_loopback_data.setdefault(str(segment_id), {}).setdefault("regionSettings", {}).setdefault(region_id,{}).setdefault(ipv,{})
            post_loopback_data[str(segment_id)]["regionSettings"][region_id][ipv] = {
                  "loopbackPool": pool,
                  "interfaces": {
                    str(iface_id): {
                      "mgmtIp": loopback_data['mgmt_ip'],
                      "label": str(label_id),
                      "zone": zone,
                      "role_id": 0
                    }
                  }
                }
            self.config["lb_iface_id"][if_index] = iface_id
            if_index = if_index + 1
            if len(set(self.segment_ids)) == 1:
                iface_count = iface_count + 1
        self.step.genInfo(f"data to post loopback orch:\n{post_loopback_data}")
        postGmsRestSession(GmsRestURL.LOOPBACK_ORCH,post_loopback_data)
        self.step.genInfo("Waiting for 90 seconds for loopback orchestration to complete")
        time.sleep(90)
        loopback_configured_data = getGmsRestSession(GmsRestURL.LOOPBACK_ORCH)
        self.step.genInfo(loopback_configured_data)
        for seg in self.segment_ids:
            config_region_ids = loopback_configured_data[str(seg)]['regionSettings'].keys()
        assert_true(set(self.region_ids) == set(config_region_ids), f"region id are not as expected in loopback orchestration explected value")

    def verify_loopback_interfaces(self,loopback_data, index=0, sps=None,):
        """
        Method to verify created loopback interfaces in appliances
        args:
        loopback_data: {} dictionary which is used while calling create_loopback_orch mtd.
        region: region name to verify loopback interfaces in appliances of that region only.
        sps: [] appliances list
        returns ipv6 loopback ips dict with sp names as keys
        """
        if sps is None:
            sps = self.sps
        lo_ipv6 = {}
        for sp in sps:
            self.step.genInfo("Verifying loopback interface in %s" % sp['name'])
            loopback_configured_data = applianceGetBySp(RestURL.LOOPBACK, sp)
            self.step.genInfo(f"Configured loopback data: {loopback_configured_data}")
            assert_true(f"lo{loopback_data['lb_iface_id'][index]}" in loopback_configured_data,
                        "Loopback interface is not created in %s" % sp['name'])
            data = loopback_configured_data['lo%s' % loopback_data['lb_iface_id'][index]]
            assert_true(data['admin'], f"admin status is not up in {sp['name']}")
            assert_true(data['vrf_id'] == self.segment_ids[index],f"segment id is not matching in {sp['name']}")
            assert_true(data['zone'] == self.zone_ids[index],f"zone id is not matching in {sp['name']}")
            assert_true(data['label'] == self.label_ids[index],f"label id is not matching in {sp['name']}")
            if loopback_data["ipv"][index] == "ipv4":
                verify_mask = self.verify_mask_ipv4
                assert_true(self.is_ipv4_in_network(data['ipaddr'], loopback_data['ip_pool'][index]),
                            "ipv4 ip is not in network ip pool")
            else:
                verify_mask = self.verify_mask_ipv6
                assert_true(self.is_ipv6_in_network(data['ipaddr'], loopback_data['ip_pool'][index]),
                            "ipv6 ip is not in network ip pool")

            assert_true(data['nmask'] == verify_mask, "mask is not matching")
            lo_ipv6[sp['name']] = data['ipaddr']
        self.step.genInfo(f"Loopback interfaces verified in sps with ips:\n{lo_ipv6}")
        return lo_ipv6

    def verify_loopback_reachability(self, src, dst_ipv6):
        """
        Method to verify loopback reachability from tgs to appliances
        Uses ping and verifies ping 0% packet loss with 10 packet transmitted.
        """
        self.step.genInfo(f"Verifying loopback reachability from {src['name']} to {dst_ipv6}")
        res = src['tgsess'].execute(f"ping -c 10 {dst_ipv6}")
        assert_true("10 packets transmitted, 10 received, 0% packet loss" in res,
                        f"Ping to {dst_ipv6} from {src['name']} failed")

    def addRegions(self, regions):
        """
        Method to add regions
        args: list of region names
        """
        self.step.genStep("Add regions %s." % regions)
        for region in regions:
            postGmsRestSession(GmsRestURL.REGIONS_NAME, {"regionName": region})

    def removeRegions(self, regions):
        """
        Method to remove regions
        args: list of region names to delete
        """
        self.step.genStep("Remove regions: %s." % regions)
        rest_data = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in regions:
            for data in rest_data:
                if region == data['regionName']:
                    self.step.genStep("Remove region: %s." % region)
                    deleteGmsRestSession(GmsRestURL.REGIONS_NAME + "/?regionId=" + str(data['regionId']))

    def assignRegions(self,sp_reg_hash):
        """
        args: sp_reg_hash dict
        {"sp_name1": "region_name1", "sp_name2" : "region_name2"}
        """
        self.step.genStep("Assign Regions to appliances.")
        sp_region = []
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for sp_name, region in sp_reg_hash.items():
            for data in regions_rest:
                if region == data['regionName']:
                    sp_region.append({"nePk": self.nepks[sp_name], "regionId": data['regionId']})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def unassignRegions(self):
        """
        Unassign regions to appliances
        """
        sp_region = []
        self.step.genStep("Unassign regions to appliances.")
        for nepk in self.nepks.values():
            sp_region.append({"nePk": nepk, "regionId": 0})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def remove_app_from_gms(self, app):
        """
        Remove appliance from GMS
        """
        self.step.genStep('Remove appliance from Orchestrator')
        deleteGmsRestSession(GmsRestURL.APPLIANCE_NEPK % self.nepks[app['name']])
    def re_add_app_to_gms(self):
        """
        Approve appliance back to GMS
        """
        self.step.genStep("Re-add appliance to Orchestrator")
        gms_json = {
            self.host: {
                "self": self.host,
                "ssl_enabled": True,
                "keepalive_count": 1,
                "port": 443
            }
        }
        if len(getGmsRestSession(GmsRestURL.APPLIANCE)) < 2:
            time.sleep(60)
            for i in range(20):
                get_apps = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
                if not get_apps:
                    get_apps = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
                    if get_apps:
                        postGmsRestSession(GmsRestURL.APPLIANCE_REDISCOVERED_ID % get_apps[0]['id'], {})
                        time.sleep(30)
                        appliancePost(RestURL.SPPORTAL_REGISTER, self.portal_post_data)
                        appliancePost(RestURL.GMS_REACHABILITY, gms_json)
                        time.sleep(150)
                len_dis = len(get_apps)
                if len_dis >= 1 and get_apps[0]['applianceInfo']['reachabilityStatus'] == 1:
                    postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % get_apps[0]['id'],
                                       {"id": self.group, "latitude": 0, "longitude": 0})
                    time.sleep(180)
                    break
        self.nepks = {}
        for sp in self.sps:
            self.nepks[sp['name']] = self.getApplianceID(sp['name'])

    def delete_loopback_orchestration(self):
        """
        Method to delete loopback orchestration.
        """
        self.step.genStep("Delete the loopback orchestration entries")
        postGmsRestSession(GmsRestURL.LOOPBACK_ORCH, {})

    def getIPTrackingStatus(self,manager):
        sess = self.spsessions[0]

        response = sess.execute("show ip-tracking manager")
        res = re.search(f"Manager  {manager}(.*\n.*)+Comment", response).group()
        lines = res.splitlines()
        status = {}
        for line in lines:
            if ":" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()

        return status

    def create_ipsla_rule(self, ip_addr):
        self.spsessions[0].execute(
           f"ip-tracking manager {self.mgr_monitor} attributes operation={self.opr_monitor};up-action={self.up_action};dn-action={self.dn_action};interval=30")
        self.spsessions[0].execute(f"ip-tracking manager {self.mgr_monitor} label-id 1") # 1 for voice
        self.spsessions[0].execute(f"ip-tracking operation {self.opr_monitor} attributes type=ip-monitor;ip-monitor-ip={ip_addr};ka=3;up-thresh=3;dn-thresh=30;"
                                   "sample-int=300;loss-up-thresh=0;loss-dn-thresh=0;rtt-up-thresh=0;rtt-dn-thresh=0;port-label=4;metric-combination=metric-or;force-dns=false")
        time.sleep(10)
    def checkIPSLAStateUp(self, manager=None, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status' % i)
            status = self.getIPTrackingStatus(manager)
            if status['Oper Status'] == 'Up':
                self.step.genStep("Oper Status Up ")
                return
            else:
                time.sleep(2)
        assert_true(False, "Status is not Up over 30 times.")

    def deleteIPSLARule(self):
        sess = self.spsessions[0]
        self.step.genStep('Delete IP SLA on appliance')
        sess.execute('no ip-tracking action %s' % self.dn_action)
        sess.execute('no ip-tracking action %s' % self.up_action)
        sess.execute('no ip-tracking manager %s' % self.mgr_monitor)
        sess.execute('no ip-tracking operation %s' % self.opr_monitor)
        time.sleep(10)

    def tearDown(self):
        # Default tearDown logic
        self.delete_loopback_orchestration()
        self.clear_config()

    def clear_config(self):
        #test case specific configs define in testsuites.
        pass


