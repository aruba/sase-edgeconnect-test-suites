import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from StcPython import StcPython
import session
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import sys
import re

class systemVxoaSpirent200NextHopTemp(SystemVxoaVRFTemp, object):
    """
        Feature: 200 next Hop
        =======

        Testcase: Temp file for 200 nExt Hop feature automation
        ---------

        Topology:
        ---------
                                                              VPLS Configured
                                                            -------------------
        Spirent STC v3 ------------------------------------|VR1-------------VR2|---------------------------Spirent STC v2
        BGP Routes                                         --------------------                 200 Next hop devices Emulated
        generated &                                         |             |
        Injected                                            |             |
                                                            |             |
                                                        ECVA-A[DUT]        ECV-B

    """
    def init(self):
        self.step.genStep(" Inside Init of Temp")

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.step.genStep(" Insifde Setup of Temp")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']

        self.intf_nh = self.drive_data['intf']
        self.tunnel_name = self.drive_data['tunnel_name']

        self.vrs = createAllVRInfo()

        self.tg_vlan = self.drive_data['tga_vlan']
        self.tg_vlan_ip = self.drive_data['tga_vlan_ip']
        self.ecv_vlan = self.drive_data['ecva_vlan']

        self.ipv6_tg = self.drive_data['ipv6_tga']
        self.ipv6_ecv = self.drive_data['ipv6_ecva']

        self.dhcp = self.drive_data['dhcp']

        self.stc_chassis_IP =[self.tb_params['SPIRENT_A_DP_IP'],
                                self.tb_params['SPIRENT_B_DP_IP'],
                                self.tb_params['SPIRENT_C_DP_IP']]

        self.port_handle_dict = {}
        self.l3_table = {}
        self.l3_unreach_table = {}
        self.subnet_table = {}
        self.total_next_hop = []

        self.sp_names = self.drive_data['sp_names']
        self.sps = []
        for sp in self.sp_names:
            self.sps.append(ApMgmGlobals.getApplianceByIndex(sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        # Overlay
        self.ol = self.drive_data['overlay_name'][0]
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False

        self.gmsrest = GmsRest()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()

        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_zones = self.drive_data['all_zones']
        self.all_segments = self.drive_data['all_segments']
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']

        self.acl_name = self.drive_data['acl_name'][0]
        self.acl_config = [self.drive_data['acl_config']]
        self.init()

    def configACL(self, state='enable'):
        self.step.genStep("Config(%s) ACL: %s" % (state, self.acl_name))
        for spsession in self.spsessions:
            for acl in self.acl_config:
                if state == 'disable':
                    self.step.genStep("Remove Access-List %s from appliance %s" % (acl[0], spsession.hostname))
                    spsession.execute('no access-list %s %s' % (self.acl_name, acl[0]))
                else:
                    self.step.genStep("Add Access-List %s on appliance %s" % (acl[0], spsession.hostname))
                    spsession.execute('access-list %s %s %s matchstr %s' % (self.acl_name, acl[0], acl[2], acl[1]))
                    spsession.execute('access-list %s %s comment ""' % (self.acl_name, acl[0]))
            time.sleep(5)

    def createOverlay(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        self.step.genStep("Setup Overlay")
        #self.ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % self.ol)
        data = {
            "name": self.ol,
            "topology": {
                "topologyType": 1,
                "hubs": [],
                "useRegions": False,
                "externalHubs": []
            },
            "match": {
                "acl": self.acl_name
            },
            "brownoutThresholds": {
                "loss": 0,
                "latency": 0,
                "jitter": 0
            },
            "wanPorts": {
                "primary": [
                    str(self.wan_labels[self.drive_data['wan_labels'][0]]),
                    str(self.wan_labels[self.drive_data['wan_labels'][1]]),
                    str(self.wan_labels[self.drive_data['wan_labels'][2]]),
                    str(self.wan_labels[self.drive_data['wan_labels'][3]])
                ],
                "secondary": [],
                "backup": [],
                "crossConnect": [
                    str(self.wan_labels[self.drive_data['wan_labels'][0]]),
                    str(self.wan_labels[self.drive_data['wan_labels'][1]]),
                    str(self.wan_labels[self.drive_data['wan_labels'][2]]),
                    str(self.wan_labels[self.drive_data['wan_labels'][3]])
                ],
                "multiCrossConnect": {}
            },
            "bondingPolicy": 2,
            "useBackupOnBrownout": False,
            "pathLoading": 3,
            "minFecPercentage": 2,
            "maxFecPercentage": 20,
            "disqualifyBehavior": 1,
            "linkReorderFrequency": 2,
            "minPOCWait": 5,
            "maxPOCWait": 100,
            "fecWaitTime": 80,
            "useSecondaryOnBrownout": False,
            "wanLabelMap": {
                "1": {
                    "priority": 0,
                    "cost": 0,
                    "boundaryBehavior": 1
                }
            },
            "trafficClass": "1",
            "tunnelUsagePolicy": {
                "1": {
                    "condition": 1,
                    "links": [
                        "1-1"
                    ]
                },
                "2": {
                    "condition": 2,
                    "links": [
                        "1-1"
                    ]
                }
            },
            "boostTraffic": False,
            "overlayFallbackOption": "3",
            "lanDscp": "trust-lan",
            "wanDscp": "be",
            "internetPolicy": {
                "policyList": [
                    "backhaul_via_overlay"
                ],
                "localBreakout": {
                    "primary": [],
                    "backup": []
                },
                "pathLoad": 1,
                "serviceLevelObjective": 1,
                "brownoutLossThreshold": 0,
                "brownoutLatencyThreshold": 0,
                "brownoutJitterThreshold": 0,
                "bandwidthThreshold": 80,
                "excludeBrownoutLinks": False
            },
            "zoneId": 0
        }
        self.ol_id = self.gmsrest.addOverlay(data)
        return self.ol_id

    def applyOverlay(self,overlay_id):
        self.gmsrest.addApplyOverlays(overlayid=overlay_id)
        self.step.genStep('Sleep 60 seconds')
        time.sleep(60)
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep(
                "Verify overlay(count:2)/underlay(count:1) tunnels are applied by overlay on %s" % sess.hostname)
            self.verifyTunnelsUpCount(sess, max_tun=2, loops=10, interval=20)

    def verifyTunnelsUpCount(self, spsession, max_tun, loops=10, interval=10, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        logging.info("Verify expected number of tunnels are created and up/active on %s." % spsession.hostname)
        enough_tunnels = False
        for j in range(loops):
            logging.info("loops: %s, executing show tunnel summary on %s" % (j, spsession.hostname))
            response = spsession.execute("show tunnel summary")
            count1 = response.count("Up - ")
            count2 = len(re.findall("passThrough_.*Up - ", response))
            if passthroughinclude:
                count = count1
                logging.info("%s tunnels are created and up/active on %s." % (count, spsession.hostname))
            else:
                count = count1 - count2
                if count > 0:
                    logging.info("%s tunnels are created and up/active except passThrough tunnels on %s." % (count, spsession.hostname))
                else:
                    logging.info("0 tunnels are created and up/active %s." % spsession.hostname)
            if count >= max_tun:
                enough_tunnels = True
                break
            time.sleep(interval)
        assert_true(enough_tunnels, "Expected number of up tunnels are not setup on %s." % spsession.hostname)

    def systemVxoaSpirent200NextHopTemp(self):
        self.step.genStep("Let the testing Begin +++++++++++++++++++++ +========== !!!!")

    def get_overlay_name(self,sp_session):
        self.step.genInfo("show overlay command executed on %s" % sp_session.hostname)
        response1 = sp_session.execute("show overlay")
        pattern1 = "Overlay Name.*\:\s+(\w+).*"
        overlay_name = re.findall(pattern1, response1, re.M)
        return overlay_name

    def get_overlay_id(self, overlay):
        #get overlay id
        self.step.genStep("Fetching Overlay id of overlay:"+overlay)
        self.bio_id = getGmsRestSession(GmsRestURL.OVERLAYS_CONFIG)
        tmp_id_bio = ""
        for i in self.bio_id:
            ##self.step.genInfo(i)
            if i['name'] == overlay:
                tmp_id_bio = i['id']
                return tmp_id_bio
            else:
                continue
        if tmp_id_bio == None:
            return False

    def getNextHopTableDetails(self, check_ping, nh_intf="wan0"):
        for loop in range(5):
            self.step.genStep("Getting Nexthop table loop : %s" % loop)
            # time.sleep(15)
            self.l3_table.clear()
            self.total_next_hop.clear()
            self.l3_unreach_table.clear()
            output = self.spsessions[0].execute('show l3 nexthop', timeout=60)
            self.total_next_hop = re.findall(r'nentries:\s*?([0-9.]+)', output, re.M)
            result = re.findall(
                r"(\S+)\s+(\S+)\s+(\d+)\s+\s+(\w+)\s+\S+\s+\[\s+(\d+)\]\s+(\w+)\:\s+(\w+|\w+\.\w+|\w+\:\w+)\s+(\S+)\s+(\w+)\:\s+(\d+)\s+(\w+)\:\s+(\w+)",
                output, re.M)
                #old one :r"(\S+)\s+(\S+)\s+(\d+)\s+\s+(\w+)\s+\S+\s+\[\s+(\d+)\]\s+(\w+)\:\s+(\w+|\w+\.\w+)\s+(\S+)\s+(\w+)\:\s+(\d+)\s+(\w+)\:\s+(\w+)",

            for i in range(len(result)):
                if result[i][6] == nh_intf and result[i][11] == "reachable":
                    self.l3_table[result[i][0]] = list(result[i][1:])
                elif result[i][6] == nh_intf and result[i][11] == "unreachable":
                    self.l3_unreach_table[result[i][0]] = list(result[i][1:])

            if len(self.l3_unreach_table) == 0:
                self.step.genInfo("\n ######################### Next hop entries reachability details #######################################\n")
                self.step.genInfo(
                     "\nIteration looped: %s \n "
                     "Unreachable Next Hop Count: %s \n "
                     "Unreachable Next Hop List: %s \n " % (
                        loop, len(self.l3_unreach_table), self.l3_unreach_table))
                break
            elif len(self.l3_unreach_table) == 1:
                if list(self.l3_unreach_table.keys())[0] == self.drive_data['bgp_neigh_ip'][0]:
                    self.step.genInfo("\n ########################### Next hop entries reachability details ######################## \n")
                    self.step.genInfo(
                        "\nIteration looped: %s \n "
                        "Unreachable Next Hop Count: %s \n "
                        "Unreachable Next Hop List: %s \n" % (
                            loop, len(self.l3_unreach_table), self.l3_unreach_table))
                    break
                else:
                    self.step.genInfo("\n ######################## Next hop entries reachability details ########################### \n")
                    self.step.genInfo(
                        "\nIteration looped: %s \n "
                        "Unreachable Next Hop Count: %s \n "
                        "Unreachable Next Hop List: %s \n " % (
                            loop, len(self.l3_unreach_table), self.l3_unreach_table))
                    for ip in list(self.l3_unreach_table.keys()):
                        self.initiate_ping(self.spsessions[0], ip)
            elif len(self.l3_unreach_table) > 1 and check_ping is True:
                self.step.genInfo(
                    "\n ###################################### Next hop entries reachability details ################################\n")
                self.step.genInfo(
                     "\nIteration looped: %s \n "
                     "Unreachable Next Hop Count: %s \n "
                     "Unreachable Next Hop List: %s \n" % (
                        loop, len(self.l3_unreach_table), self.l3_unreach_table))
                if int(len(self.l3_unreach_table)) < int(20):
                    for ip in list(self.l3_unreach_table.keys()):
                        self.initiate_ping(self.spsessions[0], ip)
                else:
                    break
            time.sleep(60)

    def verify200NextHop(self, count=200, check_ping=True, nh_intf="wan0"):
        self.getNextHopTableDetails(check_ping, nh_intf)
        if count == 200:
            self.step.genInfo(
                "\n ################################ Next Hop Result #########################################################\n")
            self.step.genInfo(
                "\nshow l3 nexthop output result for interface %s  \n "
                "------------------------------------------------------------- \n "
                "Expected results 1: Total nentries >= count \n "
                "Actual Results 1: Total nentries %s >= %s count \n "
                "Expected Results 2: Reachable = Expected \n "
                "Actual Results 2: Reachable %s = %s Expected \n " % (
                nh_intf,self.total_next_hop[0], count, len(self.l3_table), count))
            self.step.genInfo(
                "\n #########################################################################################\n")
            assert_true(int(self.total_next_hop[0]) >= count)
            assert_equal(len(self.l3_table),count)

        else:
            self.step.genInfo(
                "\n ################################### Next Hop Result ######################################################\n")
            self.step.genInfo(
                "\nshow l3 nexthop output result for interface %s  \n "
                "------------------------------------------------------------- \n "
                "Expected results 1: Total nentries <= count \n "
                "Actual Results 1: Total nentries %s <= %s count \n "
                "Expected Results 2: Reachable <= Expected \n "
                "Actual Results 2: Reachable %s <= %s Expected \n " % (
                    nh_intf, self.total_next_hop[0], count, len(self.l3_table), count))
            self.step.genInfo(
                "\n #########################################################################################\n")
            assert_true(int(self.total_next_hop[0]) <= count)
            assert_true(len(self.l3_table) <= count)

    def verify200subnet(self,count=200,search_key="LRN_BGP"):
        output = self.spsessions[0].execute('show subnet', timeout=60)
        s_line = output.splitlines()
        route_ip = []
        self.subnet_table.clear()
        for line in s_line:
            if search_key == "LRN_BGP":
                if search_key in line and line.split()[6] == self.drive_data['stc_v3_bgp_local_as'][0]:
                    route_ip.append(line.split()[0])
                    self.subnet_table[line.split()[0]] = line.split()[1:]
            else:
                if search_key in line:
                    route_ip.append(line.split()[0])
                    self.subnet_table[line.split()[0]] = line.split()[1:]

        if count == 200:
            self.step.genInfo(
                "\n #################################### Subnet Result #####################################################\n")
            self.step.genInfo(
                "\nshow subnet table output result  \n "
                "------------------------------------------ \n "
                "Expected Results : Routes Learnt = Expected \n "
                "Actual Results : Routes Learnt %s = %s Expected" % (len(self.subnet_table), count))
            self.step.genInfo(
                "\n #########################################################################################\n")
            assert_equal(int(len(self.subnet_table)), count)
        else:
            self.step.genInfo(
                "\n ##################################### Subnet Result ####################################################\n")
            self.step.genInfo(
                "\nshow subnet table output result  \n "
                "------------------------------------------ \n "
                "Expected Results : Routes Learnt = Expected \n "
                "Actual Results : Routes Learnt %s = %s Expected" % (len(self.subnet_table), count))
            self.step.genInfo(
                "\n #########################################################################################\n")
            assert_equal(int(len(self.subnet_table)), count)

    def configBGP(self):
        self.step.genStep("Creating Global BGP System configuration on the DUT Appliance  ==== %s" %self.sps[0]['name'])
        bgp_global_system_config = {
            "asn": self.drive_data['stc_v3_bgp_remote_as'][0],
            "enable": True,
            "graceful_restart_en": False,
            "log_nbr_msgs": True,
            "max_restart_time": 120,
            "remote_as_path_advertise": True,
            "rtr_id": self.drive_data['stc_v2_nxtHop_gateway_ip'][0],
            "stale_path_time": 150
        }
        ret = appliancePostBySp(RestURL.BGP_CONFIG, bgp_global_system_config, self.sps[0])
        # postGmsRestSession(GmsRestURL.APPLIANCE_PPPOE % b_ne, bgp_global_system_config)
        time.sleep(30)
        self.config_bgp_flag = 1

    def addBGPNeighbor(self):
        self.step.genStep("Adding BGP Neighbor on the DUT Appliance  ==== %s" % self.sps[0]['name'])
        self.bgp_neighbor_config = {
                                self.drive_data['stc_v3_bgp_intf_ip'][0]: {
                                      "self": self.drive_data['stc_v3_bgp_intf_ip'][0],
                                      "as_override": False,
                                      "bfd_desired": False,
                                      "enable": True,
                                      "gms_marked": True,
                                      "hold": 90,
                                      "ka": 30,
                                      "lcl_interface": "wan0",
                                      "next_hop_self": True,
                                      "password": "",
                                      "remote_as": self.drive_data['stc_v3_bgp_local_as'][0],
                                      "rtmap_inbound": "default_rtmap_bgp_inbound_br",
                                      "rtmap_outbound": "default_rtmap_bgp_outbound_br",
                                      "store_received_routes": False,
                                      "type": "Branch"
                                    }
                                }
        ret = appliancePostBySp(RestURL.BGP_CONFIG_NEIGHBOR, self.bgp_neighbor_config, self.sps[0])
        time.sleep(30)
        self.bgp_nbr_flag = 1

    def deleteBGPNeighbor(self):
        ret = applianceRestDeleteBySp(RestURL.BGP_CONFIG_NEIGHBOR_NEIGHBORID %  self.drive_data['stc_v3_bgp_intf_ip'][0], self.sps[0] )
        self.step.genInfo(ret)
        assert_equal('Neighbour settings deleted successfully.',ret)

    def disableBGPCOnfig(self):
        ret = applianceGetBySp(RestURL.BGP_CONFIG, self.sps[0])
        self.step.genInfo(ret)
        ret['enable'] = False
        self.step.genInfo(ret)
        new_ret = appliancePostBySp(RestURL.BGP_CONFIG, ret, self.sps[0])
        assert_false(applianceGetBySp(RestURL.BGP_CONFIG, self.sps[0])['enable'])

    def spirentConfiguration(self,traffic=None):
        self.step.genInfo("Spirent test configuration")
        self.stc = StcPython()
        self.sth = __import__('sth')

        self.step.genStep("Config the parameters for the logging")
        test_sta = self.sth.test_config(
            log='1',
            logfile='hlapiGen_python_BGP_logfile',
            vendorlogfile='hlapiGen_python_BGP_stcExport',
            vendorlog='1',
            hltlog='1',
            hltlogfile='hlapiGen_python_BGP_hltExport',
            hlt2stcmappingfile='hlapiGen_python_BGP_hlt2StcMapping',
            hlt2stcmapping='1',
            log_level='7');
        status = test_sta['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.test_config failed")
            self.step.genInfo(test_sta)
        else:
            self.step.genInfo("***** run self.sth.test_config successfully")

        self.step.genStep("Config the parameters for optimization and parsing")
        test_ctrl_sta = self.sth.test_control(
            action='enable');
        status = test_ctrl_sta['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.test_control failed")
            self.step.genInfo(test_ctrl_sta)
        else:
            self.step.genInfo("***** run self.sth.test_control successfully")

        self.step.genStep("Connect to chassis and reserve port list")
        for chassis_IP, port_num in zip(self.stc_chassis_IP, self.drive_data['stc_port']):
            self.sth.invoke('stc::connect '+chassis_IP)
            intStatus = self.sth.invoke('stc::create Port -under Project1 -location '+chassis_IP+'/1/1 -name  '+chassis_IP+'-1-1')
            status111 = self.sth.invoke('stc::perform attachPorts -autoConnect true -portList {'+intStatus+'}')
            self.port_handle_dict.update({chassis_IP: intStatus})
        self.step.genInfo("Port Handle list now has ====> %s" % self.port_handle_dict)
        self.stc_flag = 1
        time.sleep(60)

        self.step.genStep(" create 200 NEXT HOP devices  and config the protocol on  STC-V2 %s " % ('\t'.join(map(str,list(list((self.port_handle_dict.items()))[2])))))
        nh_dev_config = self.sth.emulation_device_config(
            mode='create',
            block_mode='ONE_NETWORK_PER_BLOCK',
            ip_version='ipv4',
            port_handle=self.port_handle_dict.get(self.stc_chassis_IP[1]),
            count=self.drive_data['count'][0],
            mac_addr=self.drive_data['stc_v2_nxtHop_mac'][0],
            intf_ip_addr=self.drive_data['stc_v2_nxtHop_intf_ip'][0],
            intf_prefix_len='24',
            gateway_ip_addr=self.drive_data['stc_v2_nxtHop_gateway_ip'][0],
            enable_ping_response='1',
            resolve_gateway_mac='true',
            intf_ip_addr_step=(lab_credentials.get('ip_0001')),
            mac_addr_step='00:00:00:00:00:01',
            router_id=self.drive_data['stc_v2_nxtHop_router_id'][0],
            router_id_step=(lab_credentials.get('ip_0001'))
        )

        time.sleep(10)
        status = nh_dev_config['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.emulation_device_config failed for NH device creation")
            self.step.genInfo(nh_dev_config)
        else:
            self.step.genInfo("***** run self.sth.emulation_device_config successfully for NH device creation")
            self.step.genInfo(nh_dev_config)
        nh_dev_handle = nh_dev_config['handle'].split()[0]
        time.sleep(10)

        self.step.genStep(" Resolving ARP  for 200 Next hop devices on %s !!" % ('\t'.join(map(str,list(list((self.port_handle_dict.items()))[1])))))
        nh_arp_status = self.sth.arp_control(
            port_handle=self.port_handle_dict.get(self.stc_chassis_IP[1]),
            arp_target='port',
            handle=nh_dev_handle,
            arpnd_report_retrieve=1,
            arp_cache_retrieve=1)
        time.sleep(20)

        self.step.genStep("Apply 200 Next Hop device creation changes to save")
        self.stc.apply()
        time.sleep(20)
        status = nh_arp_status['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.arp_control failed for NH device creation")
            self.step.genInfo(nh_arp_status)
        else:
            self.step.genInfo("***** run self.sth.arp_control successfully for NH device creation")
            self.step.genInfo(nh_arp_status)
        time.sleep(10)

        self.step.genStep(" create device for BGP and config BGP protocol on %s " % ('\t'.join(map(str,list(list((self.port_handle_dict.items()))[2])))))
        bgp_dev_config = self.sth.emulation_device_config(
            mode='create',
            block_mode='ONE_NETWORK_PER_BLOCK',
            ip_version='ipv4',
            port_handle=self.port_handle_dict.get(self.stc_chassis_IP[2]),
            count='1',
            mac_addr=self.drive_data['stc_v3_bgp_mac'][0],
            intf_ip_addr=self.drive_data['stc_v3_bgp_intf_ip'][0],
            intf_prefix_len='24',
            gateway_ip_addr=self.drive_data['stc_v3_bgp_gateway_ip'][0],
            enable_ping_response='1',
        )

        time.sleep(10)
        status = bgp_dev_config['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.emulation_device_config failed for BGP device")
            self.step.genInfo(bgp_dev_config)
        else:
            self.step.genInfo("***** run self.sth.emulation_device_config successfully for BGP device")
            self.step.genInfo(bgp_dev_config)

        bgp_dev_handle = bgp_dev_config['handle'].split()[0]

        self.step.genStep(" Resolving ARP for BGP device on %s " % ('\t'.join(map(str,list(list((self.port_handle_dict.items()))[2])))))

        bgp_arp_status = self.sth.arp_control(
            port_handle=self.port_handle_dict.get(self.stc_chassis_IP[2]),
            arp_target='device',
            handle=bgp_dev_handle,
            arpnd_report_retrieve=1,
            arp_cache_retrieve=1)

        time.sleep(10)

        status = bgp_arp_status['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.arp_control failed for BGP device ")
            self.step.genInfo(bgp_arp_status)
        else:
            self.step.genInfo("***** run self.sth.arp_control successfully for BGP device ")
            self.step.genInfo(bgp_arp_status)


        self.step.genStep(" Generate BGP  200 routes and establish the session on %s " %('\t'.join(map(str,list(list((self.port_handle_dict.items()))[2])))))
        route_create_device = self.sth.emulation_bgp_config(
            mode='enable',
            vpls_version='VERSION_00',
            update_interval='30',
            routes_per_msg='2000',
            retry_time='30',
            retries='100',
            staggered_start_time='100',
            staggered_start_enable='1',
            md5_enable='0',
            md5_key='Spirent',
            md5_key_id='1',
            ipv4_unicast_nlri='1',
            ip_stack_version='4',
            port_handle=self.port_handle_dict.get(self.stc_chassis_IP[2]),
            remote_ip_addr=self.drive_data['stc_v3_bgp_gateway_ip'][0],
            view_routes='0',
            remote_as=self.drive_data['stc_v3_bgp_remote_as'][0],
            add_path_mode='send_and_receive_add_path',
            local_as=self.drive_data['stc_v3_bgp_local_as'][0],
            gateway_asdut_enable='1',
            active_connect_enable='1',
            min_label='16',
            ip_version='4',
            bgp_session_ip_addr='interface_ip',
            sr_enable='0',
            restart_time='90',
            keepalive_interval='30',
            stale_time='90',
            route_targetfilter_enable='0',
            local_router_id=self.drive_data['stc_v3_bgp_intf_ip'][0],
            mac_address_start=self.drive_data['stc_v3_bgp_mac'][0],
            local_ip_addr=self.drive_data['stc_v3_bgp_intf_ip'][0],
            next_hop_ip=self.drive_data['stc_v3_bgp_gateway_ip'][0],
            netmask='24');

        status = route_create_device['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.emulation_bgp_config failed  for Generate BGP  200 routes and establish the session")
            self.step.genInfo(route_create_device)
        else:
            self.step.genInfo("***** run self.sth.emulation_bgp_config successfully for Generate BGP  200 routes and establish the session")
            self.step.genInfo(route_create_device)

        self.step.genStep(" START devices for Generate BGP  200 routes and establish the session ")
        route_device_list = [route_create_device['handle'].split()[0]]

        ctrl_ret1 = self.sth.emulation_bgp_control(
            handle=route_device_list,
            mode='start');

        time.sleep(30)

        status = ctrl_ret1['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.emulation_bgp_control failed for Generate BGP  200 routes and establish the session")
            self.step.genInfo(ctrl_ret1)
        else:
            self.step.genInfo("***** run self.sth.emulation_bgp_control successfully for Generate BGP  200 routes and establish the session")
            self.step.genInfo(ctrl_ret1)

        time.sleep(20)

        self.step.genStep(" create BGP Route generator | create_bgp_route_device = self.sth.emulation_bgp_route_generator")

        gen_bgp_router1 = route_create_device['handle'].split()[0]

        create_bgp_route_device = self.sth.emulation_bgp_route_generator(
            mode='create',
            handle=gen_bgp_router1,
            route_type='ipv4',
            ipv4_route_prefix_len_dist_type='fixed',
            ipv4_route_count=20,
            ipv4_route_prefix_len_start=24,
            ipv4_route_prefix_len_end=24,
            ipv4_route_ip_addr_start=self.drive_data['stc_v3_bgp_start_ip'][0],
            ipv4_route_ip_addr_end=self.drive_data['stc_v3_bgp_end_ip'][0],
            ipv4_route_next_hop=self.drive_data['stc_v3_bgp_next_hop'][0],
            ipv4_next_hop_increment=(lab_credentials.get('ip_0001')),
            ipv4_next_hop_count=self.drive_data['stc_v3_bgp_next_hop_count'][0]
        )


        time.sleep(20)
        self.step.genStep("APPLY the route generator changes to save")
        self.stc.apply()
        time.sleep(20)

        status = create_bgp_route_device['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.emulation_bgp_route_config failed for Generate BGP  200 routes and establish the session")
            self.step.genInfo(create_bgp_route_device)
        else:
            self.step.genInfo("***** run self.sth.emulation_bgp_route_config successfully for Generate BGP  200 routes and establish the session")

        self.step.genStep("STOP the devices for Generate BGP  200 routes and establish the session")
        route_device_list = [route_create_device['handle'].split()[0]]

        ctrl_ret1 = self.sth.emulation_bgp_control(
            handle=route_device_list,
            mode='stop');

        time.sleep(10)

        self.step.genStep("START the devices for Generate BGP  200 routes and establish the session")
        route_device_list = [route_create_device['handle'].split()[0]]

        ctrl_ret1 = self.sth.emulation_bgp_control(
            handle=route_device_list,
            mode='start');

        self.step.genInfo("Disable and enable BGP on GMS for ECV to establish bgp session")
        self.disableBGPCOnfig()
        self.configBGP()

    def disconnectSpirent(self):
        self.step.genStep(" ******* Clean up the spirent session, release the ports reserved for %s " % self.port_handle_dict)
        for ip , port in self.port_handle_dict.items():
            self.sth.invoke('stc::release '+ip+'/1/1')
            self.sth.invoke('stc::delete '+port+'')
            self.sth.invoke('stc::disconnect '+ip+'')
        self.step.genInfo("****** Wait for a minute post releasing ports, to make sure license is released******")
        time.sleep(60)
        del self.sth
        sys.modules.pop('sth')
        self.step.genInfo("****** Pop the sth module after release ******")

    def verifyFlow1(self, src_ip, dst_ip, port1, port2, sp, appExp=''):
        try:
            self.step.genStep(
                "Get flow details(src: %s, dst: %s, port1: %s, port2:%s)." % (src_ip, dst_ip, port1, port2))
            flows = []
            #flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
            flows = applianceGetBySp(RestURL.FLOWS_LAST5, sp)['flows']
            self.step.genInfo("Flows:%s" % flows)
            self.specific_flow = \
                [x for x in flows if
                 sorted([port1, port2]) == sorted([x[10], x[17]]) and sorted([src_ip, dst_ip]) == sorted(
                     [x[9], x[16]]) and "Icmp" in x[3]][0]
            if self.specific_flow:
                self.step.genInfo("flow matches, !!!!!")
                act_details = self.getFlowDetailRest1(src_ip, dst_ip, port1, port2, sp)[
                    'General']
                assert_equal(act_details['Stats']['Inbound LAN pkts'],act_details['Stats']['Outbound LAN pkts'])
                assert_equal(act_details['Stats']['Inbound WAN pkts'],act_details['Stats']['Outbound WAN pkts'])
                #if act_details['Stats']['Inbound WAN pkts'] == act_details['Stats']['Outbound WAN pkts'] and act_details['Stats']['Inbound LAN pkts'] == act_details['Stats']['Outbound LAN pkts']
                self.step.genStep("Traffic Test PASSED, tx packets [%s] = [%s] rx packets" % (act_details['Stats']['Inbound WAN pkts'] ,act_details['Stats']['Outbound WAN pkts']))
                flag = True
                assert_true(flag)
            else:
                # self.recSysResources(self.spsessions)
                self.step.genInfo("No matching Flows.")
                flag = False
                assert_true(flag)
        except Exception as e:
                raise AssertionError(e)

    def getFlowDetailRest(self, port, index=0, src_ip=None, dst_ip=None, sp=None):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp

        self.step.genInfo("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        self.specific_flow = sorted(self.flows, key=lambda x: x[0])[index]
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

    def getFlowDetailRest1(self, src_ip, dst_ip, port1, port2, sp):
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (self.specific_flow[0], self.specific_flow[1]), sp)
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

    def initiate_ping(self, sp, dst):
        result = sp.execute("ping -c 5 %s " % dst)
        self.step.genInfo(result)
        return result

    def getPingPercent(self,output):
        result = re.findall(r'(\d{1,3})\% packet loss',output)
        return result[0]

    def verifyFlows(self):
        self.step.genStep("Verify flows are using the correct tunnels.")

        for resent_loop in range(3):

            flows = applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows']
            t_name = "%s_%s" % (self.sps[0]['name'], i + 1)
            # self.step.genInfo("Verify flow exists: %s, %s, %s, %s." % ("experimentation-and-testing", self.dp_ips[i][0], self.dp_ips[i][1], t_name))
            for j in range(10):
                flag = True
                specific_flow = [x for x in flows if x[3] == "Icmp"
                        and sorted(self.dp_ips[i]) == sorted([x[9], x[16]]) and x[27] == t_name and x[28] == t_name and x[29] == t_name]
                if specific_flow:
                    break
                else:
                    # self.recSysResources(self.spsessions)
                    # self.step.genInfo("No flow matches, sleep 10 seconds.")
                    time.sleep(10)
                    flows = applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows']
                    flag = False

            if not flag:
                # Specific flow doesn't match even after 10 round check, exit
                self.step.genInfo("Verify flow exists: %s, %s, %s, %s." % (
                "experimentation-and-testing", self.dp_ips[i][0], self.dp_ips[i][1], t_name))
                self.step.genInfo("Specific flow doesn't match even after 10 round check.")
                self.step.genInfo(flows)
                break

            if flag: break #All flows match, exit

            self.step.genInfo("Sleep 10 second and re-send flows.")
            self.abortTraffic()
            time.sleep(10)
            self.send2kTraffic()

        assert_true(flag)

    def addpolicyroute(self, sp=None, spsession=None, passthrough_tunnel="",priority = "10", map_name="map1", default=False):
        #self.step.genStep("Add policy route for passthrough tunnels on : %s ." %sp.hostname)
        policyroute_data = {
            "options": {
                "merge": "true",
                "activeMap": map_name,
                "templateApply": "false"
              },
              "data": {
                map_name: {
                  "self": map_name,
                  "prio": {
                priority: {
                      "self": priority,
                      "comment": "",
                      "gms_marked": "false",
                      "match": {
                        "0": {
                          "acl": ""
                        }
                      },
                      "set": {
                        "0": {
                          "self": 0,
                          "auto_ena": "false",
                          "auto_mod": "default",
                          "auto_overlay": 0,
                          "auto_prefif": "none",
                          "down_action": "pass-through",
                          "drop_ena": "false",
                          "passthru_ena": "true",
                          "passthru_shape_ena": "true",
                          "peer": "",
                          "tun_pri": passthrough_tunnel
                        }
                      }
                    }
                  }
                }
              }
            }
        appliancePostBySp(RestURL.ROUTE_MAPS, policyroute_data, sp)

    def getTunnelId(self,sp_session):
        self.step.genInfo("show overlay command executed on %s" % sp_session.hostname)
        response1 = sp_session.execute("show overlay")
        pattern1 = "Overlay Name.*\:\s+(\w+).*"
        overlay_name = re.findall(pattern1, response1, re.M)
        if "ecva2" in sp_session.hostname:
            passthrough_tunnel_name = "Passthrough_MPLS2_" + overlay_name[0]
        else:
            passthrough_tunnel_name = "Passthrough_MPLS1_" + overlay_name[0]

        response = sp_session.execute("show tunnel brief")
        assert_true(passthrough_tunnel_name in response, "Expected Tunnel not found")

        pattern = 'Tunnel ' + passthrough_tunnel_name + r'.*'
        tun_name = re.search(pattern, response).group()
        assert_true("passThrough_" in tun_name, "Expected passthrough tunnel name not found")

        tun_id = ((tun_name.split(" ")[1]).split("(")[1]).split(")")[0]
        self.step.genInfo("The tunnel id is %s" % tun_id)
        return tun_id

    def rebootAppliances(self,sp_session):
        # self.skip_errors = True
        self.step.genStep("Reboot appliance %s"%sp_session.hostname)
        # for spsession in self.spsessions:
        sp_session.execute("write memory")
        sp_session.execute("reboot")
        assert_true(session.waitForAppliancesToReboot([sp_session], unreachableTimeout=1200, rebootTimeout=1200,
                                                      final_wait=60))
        for sp in self.sp_names:
            self.sps.append(ApMgmGlobals.getApplianceByIndex(sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def flap_sp_interface(self, spsession, interface, state="disable"):

        self.step.genStep("Flapping SP Interface %s state: %s" % (interface, state))
        if "disable" in state:
            spsession.execute("interface %s shutdown" % interface)
            time.sleep(20)
        else:
            spsession.execute("no interface %s shutdown" % interface)
            time.sleep(20)

    def tunnel_down(self, sp=None, tunnel_name=None):
        """
        This method is used to bring the tunnel down
        :param src:
        :param tunnel_name:
        :return:
        """
        global tunnel_id
        tunnels_data = applianceGetBySp(RestURL.TUNNELS, sp)
        for tunnel_key, tunnel_dict_value in list(tunnels_data.items()):
            if tunnel_dict_value['alias'] == tunnel_name:
                tunnel_id = tunnel_key
                break
        if tunnel_id is not None:
            self.step.genInfo("Get the data for {}".format(tunnel_id))
            tunnel_data = applianceGetBySp(RestURL.TUNNELS_ID %tunnel_id, sp)
            tunnel_data['admin'] = 'down'
            self.step.genStep("Bring the tunnel down for {}".format(tunnel_id))
            appliancePostBySp(RestURL.TUNNELS_ID %tunnel_id, tunnel_data, sp)
            self.step.genStep("Wait for 30 secs for the tunnel to get down")
            time.sleep(30)
        else:
            return False

    def tunnel_up(self, sp=None, tunnel_name=None, ike_rekey_timer=60, ipsec_rekey_timer=60):
        """
        This method is used to bring the tunnel up
        :param src:
        :param tunnel_name:
        :param ike_rekey_timer:
        :param ipsec_rekey_timer:
        :return:
        """
        global tunnel_id
        tunnels_data = applianceGetBySp(RestURL.TUNNELS, sp)
        for tunnel_key, tunnel_dict_value in list(tunnels_data.items()):
            if tunnel_dict_value['alias'] == tunnel_name:
                tunnel_id = tunnel_key
                break
        if tunnel_id is not None:
            self.step.genInfo("Get the data for {}".format(tunnel_id))
            tunnel_data = applianceGetBySp(RestURL.TUNNELS_ID %tunnel_id, sp)
            tunnel_data['admin'] = 'up'
            tunnel_data['ipsec']['ike_lifetime'] = ike_rekey_timer
            tunnel_data['ipsec']['lifetime'] = ipsec_rekey_timer
            self.step.genStep("Bring back the tunnel up for {}".format(tunnel_id))
            appliancePostBySp(RestURL.TUNNELS_ID % tunnel_id, tunnel_data, sp)
            self.step.genStep("Wait for 120 secs for the tunnel to come up")
            time.sleep(120)
        else:
            return False

    def adminDownInterface(self,spsession, intf, down=True):
        self.step.genStep("Admin down interface %s" % intf)
        action = "" if down else "no"
        cmd = action+" interface "+intf+" shutdown"
        self.step.genInfo(spsession.execute(cmd))
        response = spsession.execute('show interfaces '+intf)
        exp_status = re.findall(r'Admin up:.*', response)[0].split()[2]
        exp_status_2 = re.findall(r'Link up:.*', response)[0].split()[2]
        if down:
            assert_equal(exp_status, 'no')
            assert_equal(exp_status_2, 'no')

        else:
            assert_equal(exp_status, 'yes')
            assert_equal(exp_status_2, 'yes')

    def config_VR(self, config=True):
        self.step.genStep('CLI cmd to be configured:{}')
        if config:
            cmd = """ 
terminal length 0
config term
l2vpn vfi context vpls_core
 vpn id 100
 member <redacted-ip> encapsulation mpls
bridge-domain 110
 member GigabitEthernet2 service-instance 100
 member GigabitEthernet3 service-instance 100
 member vfi vpls_core
interface Loopback0
 ip address <redacted-ip> 255.255.255.255
 ip ospf 10 area 0
!
interface GigabitEthernet1
 ip ospf 10 area 0
 mpls ip
!
interface GigabitEthernet2
 no ip address
 negotiation auto
 service instance 100 ethernet
  encapsulation untagged
 !
!
interface GigabitEthernet3
 no ip address
 negotiation auto
 service instance 100 ethernet
  encapsulation untagged
 !
!
router ospf 10
 router-id <redacted-ip>
!
router ospf 20
 network 0.0.0.0 255.255.255.255 area 0
!
mpls ldp router-id Loopback0 force
end
write memory
"""
            cmd2 = """ 
terminal length 0
config term
l2vpn vfi context vpls_core
 vpn id 100
 member <redacted-ip> encapsulation mpls
bridge-domain 110
 member GigabitEthernet2 service-instance 100
 member GigabitEthernet3 service-instance 100
 member vfi vpls_core
!
interface Loopback0
 ip address <redacted-ip> 255.255.255.255
 ip ospf 10 area 0
!
interface GigabitEthernet1
 ip address <redacted-ip> 255.255.255.0
 ip ospf 10 area 0
 negotiation auto
 mpls ip
interface GigabitEthernet2
 no ip address
 negotiation auto
 service instance 100 ethernet
  encapsulation untagged
 !
!
interface GigabitEthernet3
 no ip address
 negotiation auto
 service instance 100 ethernet
  encapsulation untagged
 !
!
router ospf 10
 router-id <redacted-ip>
 network 0.0.0.0 255.255.255.255 area 0
!
mpls ldp router-id Loopback0 force
end
write memory
"""
        else:
            cmd = """
terminal length 0
config term
no mpls ldp router-id Loopback0 force
no router ospf 20
no router ospf 10
default interface GigabitEthernet3
default interface GigabitEthernet2
no interface loopback0
no bridge-domain 110
no l2vpn vfi context vpls_core
interface GigabitEthernet1
 no mpls ip
interface GigabitEthernet2
 ip address <redacted-ip> 255.255.255.0
interface GigabitEthernet3
 ip address <redacted-ip> 255.255.255.0
end
write memory            
"""
            cmd2 = """
terminal length 0
config term
no mpls ldp router-id Loopback0 force
no router ospf 10
default interface GigabitEthernet3
default interface GigabitEthernet2
no interface Loopback0
no bridge-domain 110
no l2vpn vfi context vpls_core
interface GigabitEthernet1
 no mpls ip
interface GigabitEthernet2
 ip address <redacted-ip> 255.255.255.0
interface GigabitEthernet3
 ip address <redacted-ip> 255.255.255.0
end
write memory
"""
        self.step.genInfo("Config being applied on VR1: \n-----------------------------------------\n%s" % cmd)
        if "VR1" in self.vrs[0]['name']:
            for line in cmd.splitlines():
                output = self.vrs[0]['vr_sess'].execute(line)

        self.step.genInfo("Config being applied on VR2: \n-----------------------------------------\n%s" % cmd2)
        if "VR2" in self.vrs[1]['name']:
            for line in cmd2.splitlines():
                output2 = self.vrs[1]['vr_sess'].execute(line)

    # def tearDown(self):
    #     try:
    #         self.step.genStep("teardown: IN TEMP ")
    #         if self.bgp_nbr_flag:
    #             self.step.genStep("teardown: Delete BGP NEIGBOR ")
    #             self.deleteBGPNeighbor()
    #         if self.config_bgp_flag:
    #             self.step.genStep("teardown: Disable BGP Config ")
    #             self.disableBGPCOnfig()
    #         if self.stc_flag:
    #             self.step.genStep("teardown: Disconnecting Spirent")
    #             self.disconnectSpirent()
    #     except Exception as e:
    #         self.step.genWarning("Exception in teardown IN TEMP :  %s" % e)
    #     finally:
    #         self.step.genStep('****** Tear Down  Complete  IN TEMP!!! ******')

