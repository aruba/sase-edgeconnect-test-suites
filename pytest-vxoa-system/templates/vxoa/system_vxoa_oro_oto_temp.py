import lab_credentials
import copy
import re

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from StcPython import StcPython

from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemVxoaOroOtoTemp(SystemVxoaVRFTemp):
    """
    This is a template file for py3_VXOA_Test_System_9.5_OTO_ORO suite
    """

    # Overload the 'init' method to initialize variables
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.tb_params = GmsTestGlobals().getTestbed().testbed['parameters']
        self.dep_vrfs = self.drive_data['dep_vrfs']
        self.dep_zones = self.drive_data['dep_zones']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.hubs_mac = self.drive_data['hubs_mac']
        # self.custom_prompt = r'\(\S+\) \*?\#'

        self.lan_labels = self.drive_data['lan_labels']
        self.wan_labels = self.drive_data['wan_labels']
        self.dep_labels = self.drive_data['dep_labels']

        self.overlay_name = "oto_oro_BIO"
        self.exp_tunnels = 4
        self.oto_tunnels_count = 0
        self.oro_oto_labels = self.drive_data['oro_oto_labels']
        self.aruba_central_details = self.drive_data['aruba_central']
        self.max_routes = self.drive_data['max_routes']

        self.loopbacks_ecxs1 = self.drive_data['loopbacks_ecxs1']
        self.ecxs1_hub1_prefix = self.drive_data['ecxs1_hub1_prefix']
        self.ecm_hub2_prefix = self.drive_data['ecm_hub2_prefix']
        self.vr1_prefix = self.drive_data['vr1_prefix']
        self.vr4_prefix = self.drive_data['vr4_prefix']
        self.bgw1_prefix = self.drive_data['bgw1_prefix']
        self.bgw2_prefix = self.drive_data['bgw2_prefix']
        self.vr5_prefix = self.drive_data['vr5_prefix']
        self.vr6_prefix = self.drive_data['vr6_prefix']
        self.oap_direct_prefix = self.drive_data['oap_direct_prefix']

        self.bgp_AS = self.drive_data['bgp_AS']
        self.bgp_neighbor_ips = self.drive_data['bgp_neighbor_ips']
        self.ospf_area = self.drive_data['ospf_area']
        self.ospf_process = self.drive_data['ospf_process']
        self.loopbackIntf = self.drive_data['loopbackIntf']
        self.loopbackzone = self.drive_data['loopbackzone']
        self.dep_interfaces = self.drive_data['dep_interfaces']


        self.allspsessions = []
        self.spsession = {}
        self.gmsrest = GmsRest()
        self.tCli = TunnelsCli()
        self.sps = ApMgmGlobals.getallAppliance()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess

        self.spsessions = self.allspsessions
        # self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        ec1_ne = [x for x in appliances if x['hostName'].endswith('1')][0]['id']
        ec2_ne = [x for x in appliances if x['hostName'].endswith('2')][0]['id']
        ec3_ne = [x for x in appliances if x['hostName'].endswith('3')][0]['id']
        ecm_ne = [x for x in appliances if x['hostName'].endswith('M')][0]['id']
        self.nepks = [ec1_ne, ec2_ne, ec3_ne, ecm_ne]
        self.nepk_dict = {}
        for apps in appliances:
            if apps['hostName'].endswith('1'):
                self.nepk_dict[apps['hostName']] = apps['id']
            elif apps['hostName'].endswith('2'):
                self.nepk_dict[apps['hostName']] = apps['id']
            elif apps['hostName'].endswith('3'):
                self.nepk_dict[apps['hostName']] = apps['id']
            elif apps['hostName'].endswith('M'):
                self.nepk_dict[apps['hostName']] = apps['id']

        # self.system_ip_ecxs1 = \
        # getGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % self.nepk_dict[self.sps[1]['name']])['lo20000']['ipaddr']
        # self.system_ip_ecm = \
        # getGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % self.nepk_dict[self.sps[0]['name']])['lo20000']['ipaddr']

        self.stc_flag = None
        self.port_handle_dict = {}
        self.stc_chassis_IP =[self.tb_params['SPIRENT_A_DP_IP'],
                                self.tb_params['SPIRENT_B_DP_IP'],
                                self.tb_params['SPIRENT_C_DP_IP'],
                                self.tb_params['SPIRENT_D_DP_IP']]

        self.init()
        #self.beyond9600 = compareApplianceVersion(self.spsessions[0], "<redacted-ip>")
        self.gms_beyond960 = compareGMSVersion('9.6.0')

    def before(self):
        pass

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


    def config_spirent_bgp_inject_routes(self, stcv, chasis_index, routes_count=500):
        self.step.genStep(" create device for BGP and config BGP protocol on %s " % ('\t'.join(map(str,list(list((self.port_handle_dict.items()))[chasis_index])))))
        bgp_dev_config = self.sth.emulation_device_config(
            mode='create',
            block_mode='ONE_NETWORK_PER_BLOCK',
            ip_version='ipv4',
            port_handle=self.port_handle_dict.get(self.stc_chassis_IP[chasis_index]),
            count='1',
            mac_addr=self.drive_data[f'stc_{stcv}_bgp_mac'][0],
            intf_ip_addr=self.drive_data[f'stc_{stcv}_bgp_intf_ip'][0],
            intf_prefix_len='24',
            gateway_ip_addr=self.drive_data[f'stc_{stcv}_bgp_gateway_ip'][0],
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

        self.step.genStep(" Resolving ARP for BGP device on %s " % ('\t'.join(map(str,list(list((self.port_handle_dict.items()))[chasis_index])))))

        bgp_arp_status = self.sth.arp_control(
            port_handle=self.port_handle_dict.get(self.stc_chassis_IP[chasis_index]),
            arp_target='device',
            handle=bgp_dev_handle,
            arpnd_report_retrieve=1,
            arp_cache_retrieve=1,
            wait="true")

        time.sleep(10)

        status = bgp_arp_status['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.arp_control failed for BGP device ")
            self.step.genInfo(bgp_arp_status)
        else:
            self.step.genInfo("***** run self.sth.arp_control successfully for BGP device ")
            self.step.genInfo(bgp_arp_status)


        self.step.genStep(f" Generate BGP  {routes_count} routes and establish the session on %s " %('\t'.join(map(str,list(list((self.port_handle_dict.items()))[chasis_index])))))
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
            port_handle=self.port_handle_dict.get(self.stc_chassis_IP[chasis_index]),
            remote_ip_addr=self.drive_data[f'stc_{stcv}_bgp_gateway_ip'][0],
            view_routes='0',
            remote_as=self.drive_data[f'stc_{stcv}_bgp_remote_as'][0],
            add_path_mode='send_and_receive_add_path',
            local_as=self.drive_data[f'stc_{stcv}_bgp_local_as'][0],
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
            local_router_id=self.drive_data[f'stc_{stcv}_bgp_intf_ip'][0],
            mac_address_start=self.drive_data[f'stc_{stcv}_bgp_mac'][0],
            local_ip_addr=self.drive_data[f'stc_{stcv}_bgp_intf_ip'][0],
            next_hop_ip=self.drive_data[f'stc_{stcv}_bgp_gateway_ip'][0],
            netmask='24')

        status = route_create_device['status']
        if (status == '0'):
            self.step.genInfo(f"run self.sth.emulation_bgp_config failed  for Generate BGP  {routes_count} routes and establish the session")
            self.step.genInfo(route_create_device)
        else:
            self.step.genInfo(f"***** run self.sth.emulation_bgp_config successfully for Generate BGP  {routes_count} routes and establish the session")
            self.step.genInfo(route_create_device)

        self.step.genStep(f" START devices for Generate BGP  {routes_count} routes and establish the session ")
        route_device_list = [route_create_device['handle'].split()[0]]

        ctrl_ret1 = self.sth.emulation_bgp_control(
            handle=route_device_list,
            mode='start');

        time.sleep(30)

        status = ctrl_ret1['status']
        if (status == '0'):
            self.step.genInfo(f"run self.sth.emulation_bgp_control failed for Generate BGP  {routes_count} routes and establish the session")
            self.step.genInfo(ctrl_ret1)
        else:
            self.step.genInfo(f"***** run self.sth.emulation_bgp_control successfully for Generate BGP  {routes_count} routes and establish the session")
            self.step.genInfo(ctrl_ret1)

        time.sleep(20)

        self.step.genStep(" create BGP Route generator | create_bgp_route_device = self.sth.emulation_bgp_route_generator")

        gen_bgp_router1 = route_create_device['handle'].split()[0]

        create_bgp_route_device = self.sth.emulation_bgp_route_generator(
            mode='create',
            handle=gen_bgp_router1,
            route_type='ipv4',
            ipv4_route_prefix_len_dist_type='fixed',
            ipv4_route_count=routes_count,
            ipv4_route_prefix_len_start=32,
            ipv4_route_prefix_len_end=32,
            ipv4_route_ip_addr_start=self.drive_data[f'stc_{stcv}_bgp_start_ip'][0],
            #ipv4_route_ip_addr_end=self.drive_data['stc_v2_bgp_end_ip'][0],
            ipv4_route_next_hop=self.drive_data[f'stc_{stcv}_bgp_next_hop'][0],
            ipv4_next_hop_increment=('0.0.0.0'),
        )


        time.sleep(20)
        self.step.genStep("APPLY the route generator changes to save")
        self.stc.apply()
        time.sleep(20)

        status = create_bgp_route_device['status']
        if (status == '0'):
            self.step.genInfo(f"run self.sth.emulation_bgp_route_config failed for Generate BGP  {routes_count} routes and establish the session")
            self.step.genInfo(create_bgp_route_device)
        else:
            self.step.genInfo(f"***** run self.sth.emulation_bgp_route_config successfully for Generate BGP  {routes_count} routes and establish the session")

        self.step.genStep(f"STOP the devices for Generate BGP  {routes_count} routes and establish the session")
        route_device_list = [route_create_device['handle'].split()[0]]

        ctrl_ret1 = self.sth.emulation_bgp_control(
            handle=route_device_list,
            mode='stop');

        time.sleep(10)

        self.step.genStep(f"START the devices for Generate BGP  {routes_count} routes and establish the session")
        route_device_list = [route_create_device['handle'].split()[0]]

        ctrl_ret1 = self.sth.emulation_bgp_control(
            handle=route_device_list,
            mode='start');
        return route_device_list

    def config_spirent_ospf_inject_routes(self,stcv, chasis_index, routes_count=500):
        """
        Configures the OSPF on the Spirent.
        stcv v1/v2/v3/v4
        chasis_index: 0/1/2/3
        :return:
        """
        device_list = []
        self.step.genStep("Configuring OSPF on Spirent")

        device_ospf_ret = self.sth.emulation_ospf_config(mode='create',
                                                         session_type='ospfv2',
                                                         authentication_mode='none',
                                                         network_type='broadcast',
                                                         #port_handle=self.spirent_port_handle[0],
                                                         port_handle=self.port_handle_dict.get(self.stc_chassis_IP[chasis_index]),
                                                         mac_address_start=self.drive_data[f'stc_{stcv}_ospf_mac'][0],
                                                         router_id=self.drive_data[f'stc_{stcv}_ospf_router_id'][0],
                                                         intf_ip_addr=self.drive_data[f'stc_{stcv}_ospf_intf_ip'][0],
                                                         gateway_ip_addr=self.drive_data[f'stc_{stcv}_ospf_gateway_ip'][0],
                                                         intf_prefix_length='24',
                                                         te_metric='0',
                                                         area_id=("0.0.0.0"))

        ospf_router = device_ospf_ret['handle'].split()[0]
        device_list.append(ospf_router)

        status = device_ospf_ret['status']
        assert_not_equal(status, '0', "run self.sth.emulation_ospf_config failed, info %s" % device_ospf_ret)
        self.step.genInfo("***** run self.sth.emulation_ospf_config successfully")

        device_ret_ospf_router = self.sth.emulation_ospf_lsa_config(type='router',
                                                                    router_virtual_link_endpt='0',
                                                                    router_route_category='undefined',
                                                                    router_asbr='0',
                                                                    adv_router_id=self.drive_data[f'stc_{stcv}_ospf_router_id'][0],
                                                                    link_state_id=('0.0.0.0'),
                                                                    router_abr='1',
                                                                    handle=ospf_router,
                                                                    mode='create')

        status = device_ret_ospf_router['status']
        assert_not_equal(status, '0',
                         "run self.sth.emulation_ospf_lsa_config failed, info %s" % device_ret_ospf_router)

        device_ret_summary_pool = self.sth.emulation_ospf_lsa_config(summary_prefix_length='32',
                                                                     summary_prefix_start=self.drive_data[f"stc_{stcv}_ospf_start_ip"],
                                                                     summary_prefix_step='1',
                                                                     summary_number_of_prefix=routes_count,
                                                                     type='summary_pool',
                                                                     summary_prefix_metric='1',
                                                                     summary_route_category='unique',
                                                                     adv_router_id=self.drive_data[f'stc_{stcv}_ospf_router_id'][0],
                                                                     handle=ospf_router,
                                                                     mode='create')

        status = device_ret_summary_pool['status']
        assert_not_equal(status, '0',
                         "run self.sth.emulation_ospf_lsa_config failed, info %s" % device_ret_summary_pool)
        self.step.genInfo("***** run self.sth.emulation_ospf_lsa_config successfully")
        # ospf config part is finished


        ##############################################################
        # start ospf devices
        ##############################################################

        ctrl_ret_ospf = self.sth.emulation_ospf_control(handle=device_list, mode='start')
        status = ctrl_ret_ospf['status']
        assert_not_equal(status, '0', "run self.sth.emulation_ospf_control failed, info %s" % ctrl_ret_ospf)
        self.step.genInfo("***** run self.sth.emulation_ospf_control successfully")

        ##############################################################
        # get ospf info
        ##############################################################

        ospfv2_info_results = self.sth.emulation_ospfv2_info(handle=device_list)
        status = ospfv2_info_results['status']
        assert_not_equal(status, '0', "run self.sth.emulation_ospfv2_info failed, info %s" % ospfv2_info_results)
        self.step.genInfo("***** run self.sth.emulation_ospfv2_info successfully, and results is:")
        self.step.genInfo(ospfv2_info_results)

        ##############################################################
        # get ospf routes info
        ##############################################################

        ospf_route_results = self.sth.emulation_ospf_route_info(handle=device_list)
        status = ospf_route_results['status']
        assert_not_equal(status, '0', "run self.sth.emulation_ospf_route_info failed, info %s" % ospf_route_results)
        self.step.genInfo("***** run self.sth.emulation_ospf_route_info successfully, and results is:")
        self.step.genInfo(ospf_route_results)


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

    def configBGP(self):
        self.step.genStep("Creating Global BGP System configuration on the DUT Appliance  ==== %s" %self.sps[0]['name'])
        bgp_global_system_config = {
            "asn": self.drive_data['stc_v2_bgp_remote_as'][0],
            "enable": True,
            "graceful_restart_en": False,
            "log_nbr_msgs": True,
            "max_restart_time": 120,
            "remote_as_path_advertise": True,
            #"rtr_id": self.drive_data['stc_v2_nxtHop_gateway_ip'][0],
            "rtr_id": self.tb_params['ECM-LAN0'],
            "stale_path_time": 150
        }
        appliancePostBySp(RestURL.BGP_CONFIG, bgp_global_system_config, self.sps[0])
        time.sleep(30)
        self.config_bgp_flag = 1

    def configospf(self):
        rtr_id = self.drive_data['stc_v1_ospf_gateway_ip'][0]
        area = ("0.0.0.0")
        interface = "lan0"
        redist_map = "default_rtmap_to_subsh"
        self.step.genStep(f'Configure OSPF on the appliance {self.sps[1]}.')
        rest_data = {"redistMapToOSPF": redist_map, "enable": True, "routerId": rtr_id}
        appliancePostBySp(RestURL.OSPF_CONFIG_SYSTEM, rest_data, self.sps[1])
        self.addOspfAreaOnSp(self.sps[1], area)
        self.addOspfInterfaceOnSp(self.sps[1], interface=interface, area=area)
        self.config_ospf_flag = 1

    def addOspfAreaOnSp(self, sp, area=('0.0.0.0'), area_type=0, redist=True, summary=True, trans_role=0):
        """
        Adds the OSPF area on the Ecorg appliance.
        :param sp:
        :param segment:
        :param area:
        :param area_type:
        :param redist:
        :param summary:
        :param trans_role:

        :return:
        """
        self.step.genStep('Configure OSPF Area %s on the appliance %s' % (area, sp['name']))
        rest_data = {}
        rest_data[area] = {"area_type": area_type, "redist": redist, "summary": summary, "translator_role": trans_role}
        appliancePostBySp(RestURL.OSPF_CONFIG_AREA, rest_data, sp)

    def addOspfInterfaceOnSp(self, sp, interface, cost=1, area=('0.0.0.0'), auth_key='', md5_pwd='', auth_type='None', comment='',
                         priority=1, transmit_delay=1, retransmit_interval=4, hello_interval=10, dead_interval=40, md5_key=0, admin_status=True, bfd=True):
        """
        Adds the OSPF interface on the ecorg appliance.
        :param sp:
        :param interface:
        :param segment:
        :param cost:
        :param area:
        :param auth_key:
        :param md5_pwd:
        :param auth_type:
        :param priority:
        :param transmit_delay:
        :param retransmit_interval:
        :param hello_interval:
        :param dead_interval:
        :param md5_key:
        :param admin_status

        :return:
        """
        data = {
                "cost": cost,
                "area": area,
                "authKey": auth_key,
                "md5Password": md5_pwd,
                "authType": auth_type,
                "bfdDesired": bfd,
                "comment": comment,
                "priority": priority,
                "transmitDelay": transmit_delay,
                "retransmitInterval": retransmit_interval,
                "helloInterval": hello_interval,
                "deadInterval": dead_interval,
                "md5Key": md5_key,
                "adminStatus": admin_status
              }
        self.step.genStep('Configure OSPF interface "%s" on the appliance %s.' % (interface, sp['name']))
        rest_data = applianceGetBySp(RestURL.OSPF_CONFIG_INTF, sp)
        rest_data[interface] = data
        appliancePostBySp(RestURL.OSPF_CONFIG_INTF, rest_data, sp)


    def disableBGPCOnfig(self):
        ret = applianceGetBySp(RestURL.BGP_CONFIG, self.sps[0])
        self.step.genInfo(ret)
        ret['enable'] = False
        self.step.genInfo(ret)
        new_ret = appliancePostBySp(RestURL.BGP_CONFIG, ret, self.sps[0])
        assert_false(applianceGetBySp(RestURL.BGP_CONFIG, self.sps[0])['enable'])

    def deleteBGPNeighbor(self, peer_ip, sps):
        ret = applianceRestDeleteBySp(RestURL.BGP_CONFIG_NEIGHBOR_NEIGHBORID %  peer_ip, sps)
        self.step.genInfo(ret)
        assert_equal('Neighbour settings deleted successfully.',ret)

    def disableOSPFConfig(self):
        self.step.genStep(f'Disable OSPF on the appliance {self.sps[1]["name"]}')
        rest_data = applianceGetBySp(RestURL.OSPF_CONFIG_SYSTEM, self.sps[1])
        rest_data['enable'] = False
        if 'routerId' not in list(rest_data.keys()):
            rest_data['routerId'] = ('0.0.0.0')
        appliancePostBySp(RestURL.OSPF_CONFIG_SYSTEM, rest_data, self.sps[1])

    def deleteOSPFInterfaceAreas(self):
        self.step.genStep(f'Delete OSPF interface and areas on the appliance {self.sps[1]["name"]}')
        self.step.genInfo("Delete ospf interface config")
        appliancePostBySp(RestURL.OSPF_CONFIG_INTF, {}, self.sps[1])
        self.step.genInfo("Delete ospf Areas config")
        appliancePostBySp(RestURL.OSPF_CONFIG_AREA, {}, self.sps[1])

    def setupDeploymentPage(self):
        self.step.genStep("Configuring Deployment Page on Appliances.")
        for sp in self.sps:
            self.step.genInfo("Updating Deployment Page on %s ." %sp['name'])
            self.sp_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            self.sp_deployment = copy.deepcopy(self.sp_org_deployment)
            for modeIf in self.sp_deployment["modeIfs"]:
                if modeIf["ifName"] in ["wan0","wan1"]:
                    ip = self.tb_params[sp['name'].split("-")[2] + "-" + modeIf["ifName"].upper()]
                    nh = self.tb_params[sp['name'].split("-")[2] + "-" + modeIf["ifName"].upper() + "-NEXTHOP"]
                    flag = True if modeIf["ifName"] == "wan0" else False
                    if len(modeIf['applianceIPs']) >= 2:
                        modeIf['applianceIPs'].pop()
                    self.step.genInfo("Configuring '%s' interface with the %s ip." % (modeIf["ifName"], ip))
                    modeIf["applianceIPs"][0]['ip'] = ip if flag else ""
                    modeIf["applianceIPs"][0]['mask'] = 24 if flag else ""
                    modeIf["applianceIPs"][0]['dhcp'] = False if flag else True
                    modeIf["applianceIPs"][0]['wanNexthop'] = nh if flag else ""
                    modeIf["applianceIPs"][0]['intf_mode'] = "static" if flag else "dhcpv4"
                    modeIf["applianceIPs"][0]['maxBW']['inbound'] = "4000"
                    modeIf["applianceIPs"][0]['maxBW']['outbound'] = "4000"
                    modeIf["applianceIPs"][0]["harden"] = 0
                    modeIf["applianceIPs"][0]["version"] = 4

            self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
            appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)
            time.sleep(20)


    def verifyArubaCentralDetails(self,bgw):
        self.step.genStep("Verify  aruba central details on the Aruba Branch Gateway")
        # aruba_url = bgw['vr_sess'].execute_with_custom_prompt_aruba_sw("show aruba-central details", prompt=self.custom_prompt,
        #                                                            timeout=10)
        aruba_url = self.execCLIOnBGW(bgw['mgmt_addr'], bgw['login'], bgw['password'], bgw['name'].split("-")[3],
                          "show aruba-central details")
        self.step.genInfo(aruba_url)
        url = re.findall(r".*IP\/URL\s+(\S+)",aruba_url)
        return url

    def verifyArubaCentralControlDetails(self,bgw):
        self.step.genStep("Verify  aruba central control-channel details on the Aruba Branch Gateway")
        # aruba_url =bgw['vr_sess'].execute_with_custom_prompt_aruba_sw("show aruba-central control-channel", prompt=self.custom_prompt,
        #                                                            timeout=10)
        aruba_url=self.execCLIOnBGW(bgw['mgmt_addr'], bgw['login'], bgw['password'], bgw['name'].split("-")[3],
                          "show aruba-central control-channel")
        self.step.genInfo(aruba_url)
        url = re.findall(r".*URL\:\s+(\S+)",aruba_url)
        return url

    def verifyOAPTunnelsOnBGW(self,bgw):
        self.step.genStep("Verify  OAP tunnels on Aruba Branch Gateway")
        # bgw['vr_sess'].execute_with_custom_prompt_aruba_sw("no paging", prompt=self.custom_prompt,
        #                                                    timeout=10)
        # tunnel_summary =bgw['vr_sess'].execute_with_custom_prompt_aruba_sw("show ip oap tunnel", prompt=self.custom_prompt,
        #                                                            timeout=10)
        tunnel_summary =self.execCLIOnBGW(bgw['mgmt_addr'], bgw['login'], bgw['password'], bgw['name'].split("-")[3],
                          "show ip oap tunnel")
        self.step.genInfo(tunnel_summary)
        self.oto_tunnels_count = 0
        # for line in tunnel_summary.splitlines():
        #     tunnel_data = re.findall(r"(data-vpnc-\S+)\s+\S+\s+\S+\s+(\S+)\s+(\S+)\s+\S+\S+\s+(\S+)", line)
        #     if tunnel_data:
        #         assert_equal('up',tunnel_data[0][1])
        #         assert_true(self.oro_oto_labels[0] or self.oro_oto_labels[1] in tunnel_data[0][0])
        #         assert_equal('HubAndSpoke',tunnel_data[0][3])


        '''
        paging
        show ip oap tunnel

        no paging
        show ip oap tunnel

        OAP Tunnel Table
        ----------------
        Tunnel                                  Device ID           Map ID    State  Routes  Up time         Type
        ------                                  ---------           ------    -----  ------  -------         ----
        data-vpnc-00:00:00:00:00:00-inet_inet                       0x50004   up             0d-12h:3m:45s   HubAndSpoke 
        data-vpnc-00:00:00:00:00:00-mpls_mpls                       0x50003   up             0d-11h:48m:48s  HubAndSpoke 
        data-vpnc-00:1b:bc:07:1d:ea-inet_inet   00:1b:bc:07:1d:ea   0x50001   up     19      0d-12h:3m:45s   HubAndSpoke 
        data-vpnc-00:1b:bc:07:1d:ea-mpls_mpls   00:1b:bc:07:1d:ea   0x50002   up     19      0d-12h:3m:45s   HubAndSpoke 
        '''

        # Regular expression to match rows
        pattern = re.compile(r"""
(?P<tunnel>data-vpnc-\S+)\s+                    # Tunnel name
(?P<device_id>\S*?)\s+                 # Device ID (optional, might be empty)
(?P<map_id>0x[0-9a-f]+)\s+             # Map ID
(?P<state>\S+)\s+                      # State
(?P<routes>\d*)\s+                     # Routes (optional, might be empty)
(?P<uptime>\d+d-\d+h:\d+m:\d+s)\s+     # Up time
(?P<type>\S+)                          # Type
""", re.VERBOSE)

        # Extract matches
        matches = [m.groupdict() for m in pattern.finditer(tunnel_summary)]
        #self.step.genInfo(matches)
        #oc = 0
        # Print matches
        for match in matches:
            self.step.genInfo(match)
            assert_equal('up', match['state'],"%s : OTO Tunnel status is Down" % bgw['name'])
            assert_true(self.oro_oto_labels[0] or self.oro_oto_labels[1] in match['tunnel'], "%s : Labels are not matched in OTO Tunnels" % bgw['name'])
            assert_equal('HubAndSpoke', match['type'],"%s : Type is not Hub and Spoke in OTO Tunnel " % bgw['name'])
            self.oto_tunnels_count += 1
        assert_equal(self.exp_tunnels,self.oto_tunnels_count, "%s : OTO Tunel counts are not matching please check for tunnel summary" % bgw['name'])

    def verifyOAPConnectionOnBGW(self,bgw):
        self.step.genStep("Verify  OAP Connection on Aruba Branch Gateway")
        # bgw['vr_sess'].execute_with_custom_prompt_aruba_sw("no paging", prompt=self.custom_prompt,
        #                                                    timeout=10)
        oap_summary =self.execCLIOnBGW(bgw['mgmt_addr'], bgw['login'], bgw['password'], bgw['name'].split("-")[3],
                          "show ip oap")
        self.step.genInfo(oap_summary)
        for line in oap_summary.splitlines():
            if 'Admin State' in line:
                admin_state = re.findall(r'Admin State:\s+(\S+)',line)
                assert_equal('UP',admin_state[0])
            elif 'Oper State' in line:
                oper_state = re.findall(r'Oper State:\s+(\S+)',line)
                assert_equal('UP', oper_state[0])
            elif 'Channel:' in line:
                channel_state = re.findall(r'Channel:\s+(\S+)',line)
                assert_equal('CONNECTED', channel_state[0])

    def execCLIOnBGW(self, ip,user,passwd,prompt_name,cmd):

        prompts = [
            'password:',  # SSH password prompt
            'Are you sure you want to continue connecting (yes/no/[fingerprint])?',  # SSH first-time warning
            'Permission denied',  # Incorrect SSH password
            pexpect.TIMEOUT,  # Timeout if something takes too long
        ]
        # new_prompts = [ '(SQA-AUTO15-BGW1) #', '(SQA-AUTO15-BGW2) #','(SQA-AUTO15-BGW1) *#', '(SQA-AUTO15-BGW2) *#']
        prompt = "[(SQA-AUTO15-"+prompt_name+") #$]"
        # Create the ssh command
        ssh_command = f"ssh "+user+"@"+ip
        # Spawn an ssh session
        #child = pexpect.spawn(ssh_command,maxread=20000)
        child = pexpect.spawn(ssh_command,maxread=10000000000)
        # Handle the first SSH prompt
        i = child.expect(prompts)

        if i == 0:  # SSH password prompt
            child.sendline(passwd)
            # child.expect(new_prompts, timeout=5)
        elif i == 1:  # SSH host verification (first-time login)
            child.sendline('yes')
            child.expect('password:')  # Now expect the password prompt
            child.sendline(passwd)
            # child.expect(new_prompts, timeout=5)
        elif i == 2:  # Permission denied (wrong password)
            print("Permission denied: wrong SSH password.")
            child.close()
            exit(1)
        elif i == 3:  # Timeout
            print("Connection timed out.")
            child.close()
            exit(1)

        child.sendline('no paging')
        child.expect(prompt, timeout=10)
        child.buffer=b""
        # child.buffer=child.buffer_type()
        child.before=""

        child.sendline(cmd)
        time.sleep(15)
        child.expect(prompt, timeout=10)
        # self.step.genInfo(str(child.buffer))
        self.step.genInfo(child.before)
        output = child.buffer.decode('utf-8')

        child.buffer=b""
        # child.buffer=child.buffer_type()
        child.before=""

        # Close the connection
        # child.sendline("exit")
        # child.expect(pexpect.EOF)
        child.close()

        return output

    def verifyOAPRoutesOnBGW(self,bgw,subnet_list=[],route_type='',mac='', exp_routes = 0):
        prefix = copy.deepcopy(subnet_list)
        route_summary = """ """
        self.step.genStep("Verify  OAP routes on  %s Aruba Branch Gateway for prefix ---> %s" % (bgw['name'],prefix))
        route_summary =self.execCLIOnBGW(bgw['mgmt_addr'],bgw['login'],bgw['password'],bgw['name'].split("-")[3],"show ip oap route")
        self.step.genInfo("\n\n++++++++++++++++++++++++START+++++++++++++++++++++++++++++++++")
        self.step.genInfo(route_summary)
        self.step.genInfo("++++++++++++++++++++++++END+++++++++++++++++++++++++++++++++\n\n")

        self.oap_route_count = 0
        for line in route_summary.splitlines():
            route_data = re.findall(r"((\d\:\d)\s{3}(\S+)\s+(\S+)\s+(\w+)\s+(\d{1,2}))", line)
            if route_data and route_data[0][2] in prefix:
                self.step.genInfo(line)
                self.step.genInfo("Matched route subnet is %s" %route_data[0][2])
                # assert_true(route_data[0][2] in prefix)
                assert_true(route_data[0][3] in mac)
                assert_true(route_type == route_data[0][4])
                self.oap_route_count+=1
                self.step.genInfo("oap route count is %s" % self.oap_route_count)
                prefix.remove(route_data[0][2])
                # self.step.genInfo("ip list now is %s" % prefix)
                if len(prefix) ==0:
                    break
        assert_true(exp_routes == self.oap_route_count, "OAP-%s not learnt on BGW , exp - %s actual-%s" %(route_type, exp_routes, self.oap_route_count))


    def verifyMaxRoutesSupported(self):
        self.step.genStep("Verify  maximum supported routes on the Aruba Branch Gateway")
        # bgw_route_counters = self.vrs[0]['vr_sess'].execute_with_custom_prompt_aruba_sw("show datapath route counters ",prompt=self.custom_prompt,timeout=10)
        bgw_route_counters = self.execCLIOnBGW(bgw['mgmt_addr'],bgw['login'],bgw['password'],bgw['name'].split("-")[3],"show datapath route counters")
        self.step.genInfo(bgw_route_counters)
        for line in bgw_route_counters.splitlines():
            if "Maximum Entries" in line:
                max_routes = re.findall(r"(\d{1,7})", line)
                break
        return max_routes

    def create_label(self, type="wan", name=None, active=True, topology=0):
        self.step.genStep("Creating label %s." % name)
        labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        label_ids = []
        for label_type, label_details in list(labels.items()):
            for label_id, detail in list(label_details.items()):
                label_ids.append(label_id)
        available_labels = []
        curr_max_label_id = sorted(map(int, label_ids))[-1]
        next_label_id = int(curr_max_label_id) + 1
        for label_type, label_details in list(labels.items()):
            if label_type == type:
                for label_id, detail in list(label_details.items()):

                    if detail['name'] == name:
                        if detail['active'] == active:
                            self.step.genInfo(
                                "Label already exists and in active State %s. No Changes required" % active)
                            available_labels.append(name)
                        elif detail['active'] == False:
                            self.step.genInfo('Label already exists and State different. Changing active State')
                            labels[type][label_id] = {"name": name, "topology": topology, "active": active}
                            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels)
                            available_labels.append(name)
                    else:
                        continue
        logger.info(available_labels)
        if name not in available_labels:
            labels[type][next_label_id] = {"name": name, "topology": topology, "active": active}
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels)
            time.sleep(60)  # waiting for labels to get pushed to appliances
            self.step.genInfo("Label %s created." % name)
        else:
            self.step.genInfo("Label already exists and in active State No Changes required")

    def create_loopback_orch(self,remove_all=False):
        if remove_all == True:
            data = {}
        else:
            self.step.genStep("configuring loopback orchestration")
            req_data ={
                "loopbackPool": (lab_credentials.get('ip_0449') + "/24"),
                "interfaces": {
                    "20000": {
                        "mgmtIp": True,
                        "label": "",
                        "zone": 0
                    }
                }
            }
            data = {"0": req_data}
            if self.gms_beyond960:
                data = {"0": {"ipv4": req_data}}

        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        postGmsRestSession(GmsRestURL.LOOPBACK_ORCH, data)
        time.sleep(120) # waiting for config to get pushed
        self.step.genStep("Loopback orchestration configured/removed")

    def arubaNetworkingCentral(self,config=False):
        self.step.genStep("Enabling/Disabling HPE Aruba Networking Central")
        data = {
                "enable": config
                }
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        postGmsRestSession(GmsRestURL.HPE_ARUBA_NETWORKING_CENTRAL, data)
        time.sleep(15) # waiting for config to get pushed
        self.step.genStep("HPE Aruba Networking Central Enabled/Disabled")

    def configHub(self, nepks = []):
        self.step.genStep("Configure appliances as Hub")
        for nepk in nepks:
            json_data={
              "id": "%s" % nepk,
              "networkRole": 1,
              "site": "",
              "sitePriority": 0
            }
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk, json_data)
        time.sleep(30)

    def unconfigHub(self, nepks = []):
        self.step.genStep("unConfigure appliances as Hub")
        for nepk in nepks:
            json_data = {
                "id": "%s" % nepk,
                "networkRole": 0
            }
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk, json_data)
        time.sleep(30)

    def verifyTunnels(self, sp=None, tunnels=None):
        if sp is None:
            sp = self.sps[0]
        if tunnels is None:
            tunnels = self.ol_tunnels
        for tunnel in tunnels:
            tunnel_flag = False
            tunnel_flag = self.tCli.verifyTunnelUp(self.spsessions[0], tunnel, loops=24, interval=20)
            if not tunnel_flag:
                self.step.genInfo("ERROR: tunnel %s did not come up" % tunnel)
                return False
        return True

    def getTunnels(self):
        return getGmsRestSession(GmsRestURL.GMS_PHYSICAL_TUNNEL)

    def getSpTunnels(self,sp):
        return applianceGetBySp(RestURL.TUNNELS_CONFIG_AND_STATE, sp)

    def configureOverlay(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' and apply it to appliances." % self.overlay_name )
        data = data = {"name": self.overlay_name,
                    "topology": {"topologyType": 2, "hubs": [], "useRegions": True, "externalHubs": []},
                    "match": {"interfaceLabel": "5"}, "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                    "wanPorts": {"primary": ["8"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                    "bondingPolicy": 2, "useBackupOnBrownout": False, "pathLoading": 3, "minFecPercentage": 2,
                    "maxFecPercentage": 20, "disqualifyBehavior": 1, "linkReorderFrequency": 2, "minPOCWait": 5,
                    "maxPOCWait": 100, "fecWaitTime": 80, "wanLabelMap": {}, "trafficClass": "1",
                    "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                    "lanDscp": "trust-lan", "wanDscp": "be",
                    "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                       "localBreakout": {"primary": ["9"], "backup": []}, "pathLoad": 1,
                                       "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                       "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                       "bandwidthThreshold": 80, "excludeBrownoutLinks": False}, "zoneId": 0,
                    "useSecondaryOnBrownout": False}

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)


    def addStaticRoutesOnSp(self, sp, segment="Default", prefixes=[], nexthop=("0.0.0.0"), interface="default", metric=50, dir="ANY", comment=' '):
        self.step.genStep("Adding routes %s on the %s segment on the appliance %s." % (prefixes, segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, sp)
        if not rest_data:
            rest_data['prefix'] = {}
        for prefix in prefixes:
            data = {
                "nhop": {
                    nexthop: {
                        "interface": {
                            interface: {
                                "metric": metric,
                                "zone_id": 0,
                                "vxlan": False
                            }
                        }
                    }
                }
            }
            rest_data['prefix'][prefix] = data
        appliancePostBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, rest_data, sp)
        time.sleep(30)

    def removeStaticRoutesOnSp(self, sp, segment="Default", prefixes=[]):
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, sp)
        if rest_data:
            self.step.genStep("Removing the routes %s on the %s segment on the appliance %s." % (prefixes, segment, sp['name']))
            for prefix in prefixes:
                rest_data['prefix'].pop(prefix, None)
            appliancePostBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, rest_data, sp)
        else:
            self.step.genInfo('No routes present')

    def addBGPNeighbor(self,sps,peer_ip,asn,intf):
        self.step.genStep("Adding BGP Neighbor on the DUT Appliance  ==== %s" % sps['name'])
        self.bgp_neighbor_config = {
                                peer_ip: {
                                      "self": peer_ip,
                                      "as_override": False,
                                      "bfd_desired": False,
                                      "enable": True,
                                      "gms_marked": True,
                                      "hold": 90,
                                      "ka": 30,
                                      "lcl_interface": intf,
                                      "next_hop_self": True,
                                      "password": "",
                                      "remote_as": asn,
                                      "rtmap_inbound": "default_rtmap_bgp_inbound_br",
                                      "rtmap_outbound": "default_rtmap_bgp_outbound_br",
                                      "store_received_routes": False,
                                      "type": "Branch"
                                    }
                                }
        ret = appliancePostBySp(RestURL.BGP_CONFIG_NEIGHBOR, self.bgp_neighbor_config, sps)
        time.sleep(30)

    def verifyBGPStatusOnVR(self,neighbor_ip,vr):
        vr.execute("enable")
        vr.execute("terminal length 0")
        vr_output = vr.execute("show ip bgp neighbor %s" % neighbor_ip)
        self.step.genInfo(vr_output)
        m1 = re.search('BGP state = (\w+)', vr_output)
        self.step.genInfo(m1)
        assert_equal('Established', m1.group(1), " BGP state is %s and not established" %m1.group(1))


    def getAllApplianceID(self, sps):
        nepk_list = [self.nepk_dict[sps[0]['name']]]
        self.step.genInfo("Appliance Nepk ids are {}.".format(nepk_list))
        return nepk_list


    def verify_subnet(self, sp, subnet, vrf="Default", route_type='oap_bgp',expected = True):
        vrf_id = self.get_segment_id(segment=vrf)
        rest_url = RestURL.SUBNETS3_ALL + "/vrfs/" + str(vrf_id)
        subnet_rest = applianceGetBySp(rest_url, sp)
        self.step.genInfo("Subnet info returned for %s on %s" % (vrf, sp['name']))
        # self.step.genInfo(subnet_rest)
        sub_entry = subnet_rest['subnets']['entries']
        subnet_list = [subnet_rest['subnets']['entries'][i]['state']['prefix'] for i in range(len(subnet_rest['subnets']['entries']))]
        self.step.genInfo("subnet_list is %s" % subnet_list)
        self.step.genInfo("Searching for subnet %s with route type %s , Expected results is %s | True-Present ,False-Should Not be Present" % (subnet, route_type, expected))
        subnet_exp_list = subnet
        if type(subnet) != list:
            subnet_exp_list = [subnet]
        subnet_found = 0
        for i in range(int(len(sub_entry))):
            if sub_entry[i]['state']['prefix'] in subnet_exp_list and sub_entry[i]['state']['learnFrom'] != "LRN_SPS_HUB":
                self.step.genInfo("Found the subnet %s, checking for attributes of prefix " % sub_entry[i]['state']['prefix'])
                assert_equal(True,sub_entry[i]['state']['learned_oap'])
                assert_equal("UP",sub_entry[i]['state']['state'])
                assert_equal(route_type,sub_entry[i]['state']['routeType'])
                subnet_found = subnet_found + 1
        # try:
        #     index = subnet_list.index(subnet)
        #     if index:
        #         subnet_found = 1
        #         self.step.genInfo("subnet %s found " % subnet)
        #     if metric != None:
        #         if subnet_rest['subnets']['entries'][index]['state']['metric'] != metric:
        #             subnet_found = 0
        #     if community != None:
        #         if community not in subnet_rest['subnets']['entries'][index]['state']['community']:
        #             subnet_found = 0
        #     if route_type != None:
        #         if route_type not in subnet_rest['subnets']['entries'][index]['state']['routeType']:
        #             subnet_found = 0
        #         else:
        #             self.step.genInfo("Found subnet %s with route type %s on %s" % (subnet, route_type, sp['name']))
        # except ValueError:
        #     subnet_found = 0
        if expected!= True:
            assert_true(subnet_found == 0, " %s FAIL: %s subnet is  learned via oap protocol on EC  which is not Expected" % (sp['name'], subnet))
            self.step.genInfo("%s PASS : %s subnet is not learned via oap protocol on EC  which is Expected" % ( sp['name'],subnet))
        else:
            assert_true(subnet_found == len(subnet_exp_list), "%s FAIL: %s subnet is not learned via oap protocol on EC which is not Expected" % (sp['name'],subnet))
            self.step.genInfo("%s PASS : %s subnet is learned via oap protocol on EC  which is Expected" % (sp['name'],subnet))


    def verify_sdwan_shared_subnet_routes(self, sp, subnet, route_from_peer, vrf="Default", expected = True):
        vrf_id = self.get_segment_id(segment=vrf)
        rest_url = RestURL.SUBNETS3_ALL + "/vrfs/" + str(vrf_id)
        subnet_rest = applianceGetBySp(rest_url, sp)
        sub_entry = subnet_rest['subnets']['entries']
        self.step.genInfo("Subnet info returned for %s on %s" % (vrf, sp['name']))
        # self.step.genInfo(subnet_rest)
        subnet_list = [subnet_rest['subnets']['entries'][i]['state']['prefix'] for i in range(len(subnet_rest['subnets']['entries']))]
        self.step.genInfo("subnet_list is %s" % subnet_list)
        self.step.genInfo("\nSearching for subnet %s with route type LRN_SPS_HUB ,\n"
                          "Expected results is %s | True-Present ,False-Should Not be Present" % (subnet, expected))
        subnet_found = 0
        for i in range(int(len(sub_entry))):
            if sub_entry[i]['state']['prefix'] == subnet and sub_entry[i]['state']['learnFrom'] == "LRN_SPS_HUB" and sub_entry[i]['state']['peername'] == route_from_peer:
                self.step.genInfo("Found the subnet %s, checking for attributes of prefix " % subnet)
                assert_equal(False,sub_entry[i]['state']['learned_oap'])
                assert_equal("UP",sub_entry[i]['state']['state'])
                subnet_found = 1

        if expected == False:
            assert_equal(0,subnet_found,"%s FAIL: %s subnet is learned via SDWAN Fabric subnet sharing on EC  which is NOT Expected" % (
                        sp['name'], subnet))
            self.step.genInfo("%s  PASS: %s subnet is NOT learned via SDWAN Fabric subnet sharing on EC  which is Expected" % (
                        sp['name'], subnet))
        elif expected == True:
            assert_equal(1, subnet_found,"%s FAIL: %s subnet is NOT learned via SDWAN Fabric subnet sharing on EC  which is NOT Expected" % (
                             sp['name'], subnet))
            self.step.genInfo("%s PASS: %s subnet is learned via SDWAN Fabric subnet sharing on EC  which is Expected" % (
                    sp['name'], subnet))

    def verify_subnet_on_vr(self, vrsession, subnet, iterations=30, interval=10, table="routing"):
        if table == "routing":
            cmd = "show ip route"
        elif table == "bgp":
            cmd = "show ip bgp"
        elif table == "ospf":
            cmd = "show ip ospf rib"
        for i in range(iterations):
            logging.info("Iteration: %s/%s, Interval: %s" % (i+1, iterations, interval))
            output = vrsession.execute(cmd)
            if subnet in output:
                return 1
            else:
                time.sleep(interval)
                continue
        return 0


    def verifyVrOspfRoutesNotPresent(self, vr, exp_routes=[]):
        self.step.genStep('Verifying OSPF routes on the VR - %s PREFIX should not be present %s.' % ( exp_routes, vr['name']))
        act_routes = self.getVrOspfRoutes(vr['vr_sess'], full_details=False)
        act_routes = [x.split('/')[0] for x in act_routes]
        assert_false(all([True if x in act_routes else False for x in exp_routes]), 'RESULT : NOT EXPECTED OSPF routes %s are PRESENT on the VR %s.' % (exp_routes, vr['name']))

    def tearDown(self):
        try:
            self.step.genStep("in oro oto temp tear down")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
