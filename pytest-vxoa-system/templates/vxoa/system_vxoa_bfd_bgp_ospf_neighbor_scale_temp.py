import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.OSPF_SP_lib import *
from templates.vxoa.system_vxoa_bfd_temp import SystemVxoaVrfBfdTemp
import ipaddress
import time
import random
import pdb
import sys


class SystemVxoaBfdBgpOspfNeighborScaleTemp(SystemVxoaVrfBfdTemp):
    """
    This is a template for bgp/ospf neighbor scale to 64.
    Steps:
        1. Initialize Spirent and reserve the ports.
        2. Configure BGP on Spirent.
        3. Configure BGP on SP.
        4. Verify BGP peers state on SP.
        5. Verify BGP routes on SP.
        6. Verify BGP routes re-distribution from one SP to another SP via SD-WAN fabric.
        7. Configure OSPF on Spirent.
        8. Configure OSPF on SP.
        9. Verify OSPF neighbors state on SP.
        10. Verify OSPF routes on SP.
        11. Verify OSPF routes re-distribution from one SP to another SP via SD-WAN fabric.

    author: npadala, lab_user
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sp_a1 = self.sps[0]
        self.sp_a2 = self.sps[1]
        self.sp_b = self.sps[2]
        self.sp_a1_session = self.allspsessions[0]
        self.sp_a2_session = self.allspsessions[1]
        self.sp_b_session = self.allspsessions[2]
        self.segments = self.drive_data['all_segments']
        self.default_segment = self.segments[0]
        self.red_segment = self.segments[1]
        self.green_segment = self.segments[2]
        self.yellow_segment = self.segments[3]
        self.orange_segment = self.segments[4]
        self.black_segment = self.segments[5]
        self.default_segment_rtr_id = self.drive_data['default_segment_rtr_id'][0]
        self.red_segment_rtr_id = self.drive_data['red_segment_rtr_id'][0]
        self.green_segment_rtr_id = self.drive_data['green_segment_rtr_id'][0]
        self.yellow_segment_rtr_id = self.drive_data['yellow_segment_rtr_id'][0]
        self.orange_segment_rtr_id = self.drive_data['orange_segment_rtr_id'][0]
        self.black_segment_rtr_id = self.drive_data['black_segment_rtr_id'][0]
        self.sp_bgp_asn = self.drive_data['sp_bgp_asn'][0]
        self.spirent_bgp_asn = self.drive_data['spirent_bgp_asn'][0]
        self.ecvb_intfs = self.drive_data['ecvb_interfaces']
        self.ecva1_intfs = self.drive_data['ecva1_interfaces']
        self.ecvb_lan_intfs = self.drive_data['ecvb_lan_interfaces']
        self.ecvb_lan_ips = [self.tb_params[x] for x in self.drive_data['ecvb_lan_intf_perfv']]
        self.ecvb_lan0_ip = self.ecvb_lan_ips[0]
        self.ecvb_lan0_sub_intf_ips = [str(ipaddress.ip_address(self.ecvb_lan0_ip) + 256*256*i) for i in range(1, 9)]
        self.ecvb_lan0_vlan_ids = [str(10 * i) for i in range(1, 9)]
        self.ecvb_sub_intf_ip_of_vlan_id = dict(zip(self.ecvb_lan0_vlan_ids, self.ecvb_lan0_sub_intf_ips))
        self.spirent_bgp_rtr_id_start_val = self.drive_data['spirent_bgp_rtr_id_start_val'][0]
        self.spirent_bgp_rts_start_val = self.drive_data['spirent_bgp_rts_start_val'][0]
        self.spirent_ospf_rtr_id_start_val = self.drive_data['spirent_ospf_rtr_id_start_val'][0]
        self.spirent_ospf_rts_start_val = self.drive_data['spirent_ospf_rts_start_val'][0]
        self.default_ospf_rtmap = self.drive_data['ospf_rtmap'][0]
        self.default_subsh_rtmap = self.drive_data['subsh_rtmap'][0]
        self.default_bgp_inbound_rtmap = self.drive_data['bgp_inbound_rtmap'][0]
        self.default_bgp_outbound_rtmap = self.drive_data['bgp_outbound_rtmap'][0]
        self.bgp_inbound_prio = self.drive_data['bgp_inbound_prio']
        self.config_custom_bgp_rtmaps = False
        self.config_custom_ospf_rtmaps = False
        self.config_mix_of_default_and_custom_bgp_rtmaps = False
        self.config_mix_of_default_and_custom_ospf_rtmaps = False
        self.custom_bgp_inbound_rtmaps = []
        self.custom_bgp_outbound_rtmaps = []
        self.custom_ospf_outbound_rtmaps = []
        self.exp_bgp_rts_on_sp = []
        self.curr_bgp_peers_cnt = 0         # Don't change this parameter, using this in addBgpPeers Method
        self.ospf_area = self.drive_data['ospf_area'][0]
        self.rts_per_device = 10
        self.sth = __import__('sth')
        self.spirent_b_port = self.tb_params['SPIRENT_B_PORT']
        self.spirent_b_slot = self.tb_params['SPIRENT_B_SLOT']
        self.spirent_b_chassis_ip = self.tb_params['SPIRENT_B_DP_IP']
        self.spirent_port_handle = None
        self.spirent_bgp_conf_prep_data = None
        self.spirent_bgp_conf_data = None
        self.spirent_ospf_conf_prep_data = None
        self.spirent_ospf_conf_data = None
        self.sp_bgp_conf_data = None
        self.sp_ospf_conf_data = None
        self.sp_bgp_peer_start_val = None
        self.sp_ospf_neighbor_start_val = None
        self.sender_sp = self.sp_b
        self.receiver_sp = self.sp_a1
        self.init()
        self.step.genInfo("Completed Initial setup")

    def before(self):
        pass

    def after(self):
        pass

    def systemVxoaBfdBgpOspfNeighborScaleTemp(self):
        self.before()
        self.spirentInit()
        if self.spirent_bgp_conf_prep_data and self.sp_bgp_conf_data:
            self.spirent_bgp_conf_data = self.prepareSpirentBgpConfigData(self.spirent_bgp_conf_prep_data)
            self.configBgpOnSpirent(self.spirent_bgp_conf_data)
            self.configBgpOnSp(self.sp_bgp_conf_data)

        if self.spirent_ospf_conf_prep_data and self.sp_ospf_conf_data:
            self.spirent_ospf_conf_data = self.prepareSpirentOspfConfigData(self.spirent_ospf_conf_prep_data)
            self.configOspfOnSpirent(self.spirent_ospf_conf_data)
            self.configOspfOnSp(self.sp_ospf_conf_data)

        if self.spirent_bgp_conf_prep_data and self.sp_bgp_conf_data:
            self.verifyBgpPeersStateOnSp()
            if not self.exp_bgp_rts_on_sp:
                self.exp_bgp_rts_on_sp = self.prepareExpBgpRoutesOnSp()
            self.verifySpBgpRoutes(self.exp_bgp_rts_on_sp)
            time.sleep(30)
            self.verifySpToSpBgpRedist(self.sender_sp, self.receiver_sp)

        if self.spirent_ospf_conf_prep_data and self.sp_ospf_conf_data:
            self.verifyOspfNeighborsStateOnSp()
            self.verifySpOspfRoutes(self.prepareExpOspfRoutesOnSp())
            time.sleep(30)
            self.verifySpToSpOspfRedist(self.sender_sp, self.receiver_sp)

        # Sometimes spirent bfd_info method calls are resulting in error
        # so call to this method is commented out
        #self.get_spirent_bfd_info()

        # Verify bfd sessions
        self.after()

    def spirentInit(self):
        ##############################################################
        # config the parameters for the logging
        ##############################################################
        self.step.genStep("Started Spirent initialization")
        test_sta = self.sth.test_config(
            log='1',
            logfile='py_hltapi_logfile',
            vendorlogfile='py_hltapi_stcExport',
            vendorlog='1',
            hltlog='1',
            hltlogfile='py_hltapi_hltExport',
            hlt2stcmappingfile='py_hltapi_hlt2StcMapping',
            hlt2stcmapping='1',
            log_level='7')

        status = test_sta['status']
        assert_not_equal(status, '0', "run self.sth.test_config failed, info: %s " % test_sta)
        self.step.genInfo("***** run self.sth.test_config successfully")

        ##############################################################
        # config the parameters for optimization and parsing
        ##############################################################

        test_ctrl_sta = self.sth.test_control(action='enable')

        status = test_ctrl_sta['status']
        assert_not_equal(status, '0', "run self.sth.test_control failed, info: %s" % test_ctrl_sta)
        self.step.genInfo("***** run self.sth.test_control successfully")

        ##############################################################
        # connect to chassis and reserve port list
        ##############################################################

        i = 0
        device = self.spirent_b_chassis_ip
        port_list = [self.spirent_b_slot + '/' + self.spirent_b_port]
        self.spirent_port_handle = []
        intStatus = self.sth.connect(device=device, port_list=port_list, break_locks=1, offline=0)

        status = intStatus['status']

        if status == '1':
            for port in port_list:
                self.spirent_port_handle.append(intStatus['port_handle'][device][port])
                self.step.genInfo("\n reserved ports %s:%s" % (port, self.spirent_port_handle[i]))
                i += 1
        else:
            self.step.genInfo("\nFailed to retrieve port handle!\n")
            self.step.genInfo(self.spirent_port_handle)


        ##############################################################
        # get the device info
        ##############################################################

        device_info = self.sth.device_info(ports='', port_handle=self.spirent_port_handle[0], fspec_version='')

        status = device_info['status']
        assert_not_equal(status, '0', "run self.sth.device_info failed, info %s" % device_info)
        self.step.genInfo("***** run self.sth.device_info successfully")
   
        # mac_addr_counter is used while configuring bfd for ospf
        # First mac address for bfd router is 00:10:94:00:00:02
        # And it increments by 1 for each new bfd router
        # This is required only for ospf bfd configuration
        self.mac_addr_counter = 2

    def prepareSpirentBgpConfigData(self, spirent_bgp_conf_prep_data):
        """
        Prepares the complete Spirent BGP configuration data using the minimal data
        :param spirent_bgp_conf_prep_data: required data for preparing Spirent bgp configuration data.
         e.g: self.spirent_bgp_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[0], 'no_of_bgp_devices': 2, 'no_of_routes_per_device': self.rts_per_device},
                                                 {'vlan_id': self.ecvb_lan0_vlan_ids[1], 'no_of_bgp_devices': 2, 'no_of_routes_per_device': self.rts_per_device},
                                                 {'vlan_id': self.ecvb_lan0_vlan_ids[2], 'no_of_bgp_devices': 2, 'no_of_routes_per_device': self.rts_per_device}]

        :return spirent_bgp_conf_data: Spirent bgp configuration data.
        """
        spirent_bgp_rts_start_prefixes = []
        rts_start_prefix = str(ipaddress.ip_address(self.spirent_bgp_rts_start_val) - spirent_bgp_conf_prep_data[0][
            'no_of_routes_per_device'])

        for data in spirent_bgp_conf_prep_data:
            rts_start_prefixes = []
            for device_cnt in range(data['no_of_bgp_devices']):
                rts_start_prefix = str(ipaddress.ip_address(rts_start_prefix) + data['no_of_routes_per_device'])
                rts_start_prefixes.append(rts_start_prefix)
            spirent_bgp_rts_start_prefixes.append(rts_start_prefixes)

        local_router_id = str(ipaddress.ip_address(self.spirent_bgp_rtr_id_start_val))
        spirent_bgp_conf_data = []
        for loop_cnt, data in enumerate(spirent_bgp_conf_prep_data):
            ecvb_sub_intf_ip = self.ecvb_sub_intf_ip_of_vlan_id[str(data['vlan_id'])]
            local_ip_addr = '.'.join(ecvb_sub_intf_ip.split('.')[:3]) + '.101'
            for device_cnt in range(data['no_of_bgp_devices']):
                local_router_id = str(ipaddress.ip_address(local_router_id))
                local_ip_addr = str(ipaddress.ip_address(local_ip_addr))
                spirent_bgp_asn = str(data['spirent_bgp_asn']) if 'spirent_bgp_asn' in data else '200'
                sp_bgp_asn = str(data['sp_bgp_asn']) if 'sp_bgp_asn' in data else '100'
                spirent_bgp_conf_data.append({'remote_ip_addr': ecvb_sub_intf_ip,
                                              'vlan_id': str(data['vlan_id']),
                                              'local_router_id': local_router_id,
                                              'local_ip_addr': local_ip_addr,
                                              'next_hop_ip': ecvb_sub_intf_ip,
                                              'route_conf_start_prefix': spirent_bgp_rts_start_prefixes[loop_cnt][device_cnt],
                                              'route_conf_num_routes': str(data['no_of_routes_per_device']),
                                              'local_as': spirent_bgp_asn,
                                              'remote_as': sp_bgp_asn})
                local_router_id = str(ipaddress.ip_address(local_router_id) + 1)
                local_ip_addr = str(ipaddress.ip_address(local_ip_addr) + 1)
        self.step.genInfo('Spirent BGP config data: %s' % spirent_bgp_conf_data)
        return spirent_bgp_conf_data

    def configBgpOnSpirent(self, spirent_bgp_conf_data):
        """
        Configures the BGP on the Spirent.
        :param spirent_bgp_conf_data: Spirent bgp configuration data.
            Please use the return value of the method prepareSpirentBgpConfigData instead of manual data.

        :return
        """
        device_list = []

        ##############################################################
        # create device and config the protocol on it
        ##############################################################
        self.step.genStep("Configuring BGP on Spirent")
        for conf_data in spirent_bgp_conf_data:
            # start to create the device: Device 1
            device_ret = self.sth.emulation_bgp_config(
                mode='enable',
                port_handle=self.spirent_port_handle[0],
                remote_ip_addr=conf_data['remote_ip_addr'],
                remote_as=conf_data['remote_as'],
                add_path_mode='send_and_receive_add_path',
                local_as=conf_data['local_as'],
                vlan_id=conf_data['vlan_id'],
                local_router_id=conf_data['local_router_id'],
                local_ip_addr=conf_data['local_ip_addr'],
                next_hop_ip=conf_data['next_hop_ip'],
                netmask='24',
                bfd_registration=1)

            status = device_ret['status']
            assert_not_equal(status, '0', "run self.sth.emulation_bgp_config failed, info %s" % device_ret)
            self.step.genInfo("***** run self.sth.emulation_bgp_config successfully")

            bgp_router = device_ret['handle'].split()[0]
            device_list.append(bgp_router)

            # Used while configuring bfd for ospf
            #  
            self.mac_addr_counter += 1

            device_ret_route = self.sth.emulation_bgp_route_config(handle=bgp_router,
                                                              mode='add',
                                                              as_path='as_seq:' + conf_data['local_as'],
                                                              next_hop_set_mode='manual',
                                                              next_hop_ip_version='4',
                                                              next_hop=conf_data['local_ip_addr'],
                                                              prefix=conf_data['route_conf_start_prefix'],
                                                              netmask=('255.255.255.255'),
                                                              prefix_step='1',
                                                              num_routes=conf_data['route_conf_num_routes'],
                                                              atomic_aggregate='0',
                                                              next_hop_increment_per_router=(lab_credentials.get('ip_0001')),
                                                              route_category='unique',
                                                              use_device_addr_as_next_hop='false')

            status = device_ret_route['status']
            assert_not_equal(status, '0', "run self.sth.emulation_bgp_route_config failed, info %s " % device_ret_route)
            self.step.genInfo("***** run self.sth.emulation_bgp_route_config successfully")

        # config part is finished

        ##############################################################
        # start devices
        ##############################################################

        ctrl_ret = self.sth.emulation_bgp_control(handle=device_list, mode='start')

        status = ctrl_ret['status']
        assert_not_equal(status, '0', "run self.sth.emulation_bgp_control failed, info %s " % ctrl_ret)
        self.step.genInfo("***** run self.sth.emulation_bgp_control successfully")

        ##############################################################
        # start to get the device results
        ##############################################################

        results_ret = self.sth.emulation_bgp_info(handle=device_list, mode='stats')

        status = results_ret['status']
        assert_not_equal(status, '0', "run self.sth.emulation_bgp_info failed, info %s " % results_ret)
        self.step.genInfo("***** run self.sth.emulation_bgp_info successfully, and results is:")
        self.step.genInfo(results_ret)

        for device in device_list:
            results_ret = self.sth.emulation_bgp_route_info(handle=device, mode='advertised')

            status = results_ret['status']
            assert_not_equal(status, '0', "run self.sth.emulation_bgp_route_info failed, info %s" % results_ret)
            self.step.genInfo("***** run self.sth.emulation_bgp_route_info successfully, and results is:")
            self.step.genInfo(results_ret)

    def prepareSpirentOspfConfigData(self, spirent_ospf_conf_prep_data):
        """
        Prepares the complete Spirent OSPF configuration data using the minimal data
        :param spirent_ospf_conf_prep_data: required data for preparing Spirent bgp configuration data.
         e.g: self.spirent_ospf_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[0], 'no_of_ospf_devices': 5, 'no_of_routes_per_device': self.rts_per_device},
                                                  {'vlan_id': self.ecvb_lan0_vlan_ids[1], 'no_of_ospf_devices': 5, 'no_of_routes_per_device': self.rts_per_device},
                                                  {'vlan_id': self.ecvb_lan0_vlan_ids[2], 'no_of_ospf_devices': 5, 'no_of_routes_per_device': self.rts_per_device}]

        :return spirent_ospf_conf_data: Spirent OSPF configuration data.
        """
        spirent_ospf_rts_start_prefixes = []
        rts_start_prefix = str(ipaddress.ip_address(self.spirent_ospf_rts_start_val))

        for data in spirent_ospf_conf_prep_data:
            rts_start_prefixes = []
            for device_cnt in range(data['no_of_ospf_devices']):
                rts_start_prefixes.append(rts_start_prefix)
                rts_start_prefix = str(ipaddress.ip_address(rts_start_prefix) + data['no_of_routes_per_device'])
            spirent_ospf_rts_start_prefixes.append(rts_start_prefixes)
        router_id = str(ipaddress.ip_address(self.spirent_ospf_rtr_id_start_val))
        spirent_ospf_conf_data = []
        for loop_cnt, data in enumerate(spirent_ospf_conf_prep_data):
            ecvb_sub_intf_ip = self.ecvb_sub_intf_ip_of_vlan_id[str(data['vlan_id'])]
            intf_ip_addr = '.'.join(ecvb_sub_intf_ip.split('.')[:3]) + '.101'
            for device_cnt in range(data['no_of_ospf_devices']):
                router_id = str(ipaddress.ip_address(router_id))
                intf_ip_addr = str(ipaddress.ip_address(intf_ip_addr))
                area_id = data['area_id'] if 'area_id' in data else ('0.0.0.0')
                spirent_ospf_conf_data.append({'vlan_id': str(data['vlan_id']),
                                               'router_id': router_id,
                                               'intf_ip_addr': intf_ip_addr,
                                               'gateway_ip_addr': ecvb_sub_intf_ip,
                                               'adv_router_id': router_id,
                                               'area_id': area_id,
                                               'summary_prefix_start': spirent_ospf_rts_start_prefixes[loop_cnt][device_cnt],
                                               'summary_number_of_prefix': str(data['no_of_routes_per_device'])})
                router_id = str(ipaddress.ip_address(router_id) + 1)
                intf_ip_addr = str(ipaddress.ip_address(intf_ip_addr) + 1)
        self.step.genInfo('Spirent OSPF config data: %s' % spirent_ospf_conf_data)
        return spirent_ospf_conf_data

    def configOspfOnSpirent(self, spirent_ospf_conf_data):
        """
        Configures the BGP on the Spirent.
        :param spirent_ospf_conf_data: Spirent ospf configuration data.
            Please use the return value of the method prepareSpirentOspfConfigData instead of manual data.

        :return:
        """
        device_list = []
        self.bfd_device_list = []
        bfd_session_discriminator = 1
        self.step.genStep("Configuring OSPF and BFD on Spirent")
        for conf_data in spirent_ospf_conf_data:
            device_ospf_ret = self.sth.emulation_ospf_config(mode='create',
                                                        session_type='ospfv2',
                                                        authentication_mode='none',
                                                        network_type='broadcast',
                                                        port_handle=self.spirent_port_handle[0],
                                                        vlan_cfi='0',
                                                        vlan_id=conf_data['vlan_id'],
                                                        vlan_user_priority='7',
                                                        router_id=conf_data['router_id'],
                                                        intf_ip_addr=conf_data['intf_ip_addr'],
                                                        gateway_ip_addr=conf_data['gateway_ip_addr'],
                                                        intf_prefix_length='24',
                                                        te_metric='0',
                                                        area_id=conf_data['area_id'],
                                                        bfd_registration=1)

            ospf_router = device_ospf_ret['handle'].split()[0]
            device_list.append(ospf_router)
            status = device_ospf_ret['status']
            assert_not_equal(status, '0', "run self.sth.emulation_ospf_config failed, info %s" % device_ospf_ret)
            self.step.genInfo("***** run self.sth.emulation_ospf_config successfully")

            # Using following approach of converting integer self.mac_addr_counter to 
            # hex mac_end, as expected self.mac_addr_counter is less than 256, this approach
            # doesn't work if it goes beyond 255
            mac_end = hex(self.mac_addr_counter)
            mac_end = re.sub('0x', '', mac_end)
            if len(mac_end) == 1:
                mac_end = '0' + mac_end
            device_bfd_ret = self.sth.emulation_bfd_config(
                                                  mode = 'create',
                                                  ip_version = 'IPv4',
                                                  vlan_id_mode1 = 'increment',
                                                  session_discriminator = bfd_session_discriminator,
                                                  remote_ip_addr = conf_data['gateway_ip_addr'],
                                                  remote_ip_addr_step = (lab_credentials.get('ip_0001')),
                                                  port_handle = self.spirent_port_handle[0],
                                                  vlan_ether_type1 = 'vlan_tag_0x8100',
                                                  vlan_id1 = conf_data['vlan_id'],
                                                  vlan_id_step1 = '1',
                                                  local_mac_addr_step = '00:00:00:00:00:01',
                                                  local_mac_addr = '00:10:94:00:00:%s' % mac_end,
                                                  intf_ip_addr = conf_data['intf_ip_addr'],
                                                  gateway_ip_addr = conf_data['gateway_ip_addr'],
                                                  gateway_ip_addr_step= ('0.0.0.0'),
                                                  intf_ip_addr_step = (lab_credentials.get('ip_0001')),
                                                  echo_rx_interval = '0',
                                                  active_mode = 'active',
                                                  detect_multiplier = '3')

            bfd_router = device_bfd_ret['handle'].split()[0]
            self.bfd_device_list.append(bfd_router)
            status = device_bfd_ret['status']
            assert_not_equal(status, '0', "run self.sth.emulation_bfd_config failed, info %s" % device_bfd_ret)
            self.step.genInfo("***** run self.sth.emulation_bfd_config successfully")

            bfd_session_discriminator += 1
            self.mac_addr_counter += 1

            device_ret_ospf_router = self.sth.emulation_ospf_lsa_config(type='router',
                                                                   router_virtual_link_endpt='0',
                                                                   router_route_category='undefined',
                                                                   router_asbr='0',
                                                                   adv_router_id=conf_data['adv_router_id'],
                                                                   link_state_id=('0.0.0.0'),
                                                                   router_abr='1',
                                                                   handle=ospf_router,
                                                                   mode='create')

            status = device_ret_ospf_router['status']
            assert_not_equal(status, '0', "run self.sth.emulation_ospf_lsa_config failed, info %s" % device_ret_ospf_router)
            self.step.genInfo("***** run self.sth.emulation_ospf_lsa_config successfully")

            device_ret_summary_pool = self.sth.emulation_ospf_lsa_config(summary_prefix_length='32',
                                                                    summary_prefix_start=conf_data['summary_prefix_start'],
                                                                    summary_prefix_step='1',
                                                                    summary_number_of_prefix=conf_data['summary_number_of_prefix'],
                                                                    type='summary_pool',
                                                                    summary_prefix_metric='1',
                                                                    summary_route_category='unique',
                                                                    adv_router_id=conf_data['adv_router_id'],
                                                                    handle=ospf_router,
                                                                    mode='create')

            status = device_ret_summary_pool['status']
            assert_not_equal(status, '0', "run self.sth.emulation_ospf_lsa_config failed, info %s" % device_ret_summary_pool)
            self.step.genInfo("***** run self.sth.emulation_ospf_lsa_config successfully")
        # ospf config part is finished

        ##############################################################
        # start ospf devices
        ##############################################################

        ctrl_ret_bfd = self.sth.emulation_bfd_control(handle=self.bfd_device_list, mode='start')
        status = ctrl_ret_bfd['status']
        assert_not_equal(status, '0', "run self.sth.emulation_bfd_control failed, info %s" % ctrl_ret_bfd)
        self.step.genInfo("***** run self.sth.emulation_bfd_control successfully")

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


    def get_spirent_bfd_info(self):
        # Sometimes following bfd_info spirent method calls are resulting in error
        # so call to this method is commented out
        bfd_info_results = self.sth.emulation_bfd_info(mode='bfd_stats', port_handle=self.spirent_port_handle[0])
        status = bfd_info_results['status']
        assert_not_equal(status, '0', "run self.sth.emulation_bfd_info failed, info %s" % bfd_info_results)
        self.step.genInfo("***** run self.sth.emulation_bfd_info successfully, and results is:")
        self.step.genInfo(bfd_info_results)

        bfd_info_results = self.sth.emulation_bfd_info(mode='aggregate_stats', port_handle=self.spirent_port_handle[0])
        status = bfd_info_results['status']
        assert_not_equal(status, '0', "run self.sth.emulation_bfd_info mode=aggregate_stats failed, info %s" % bfd_info_results)
        self.step.genInfo("***** run self.sth.emulation_bfd_info successfully, and results is:")
        self.step.genInfo(bfd_info_results)

        bfd_info_results = self.sth.emulation_bfd_info(mode='learned_info', port_handle=self.spirent_port_handle[0])
        status = bfd_info_results['status']
        assert_not_equal(status, '0', "run self.sth.emulation_bfd_info mode=learned_info failed, info %s" % bfd_info_results)
        self.step.genInfo("***** run self.sth.emulation_bfd_info successfully, and results is:")
        self.step.genInfo(bfd_info_results)

    def spirentCleanup(self):
        ##############################################################
        # clean up the session, release the ports reserved and cleanup the dbfile
        ##############################################################
        self.step.genStep("Cleanup Spirent configuration")
        cleanup_sta = self.sth.cleanup_session(port_handle=self.spirent_port_handle[0], clean_dbfile='1')

        status = cleanup_sta['status']
        assert_not_equal(status, '0', "run self.sth.cleanup_session failed, info %s" % cleanup_sta)
        self.step.genInfo("***** run self.sth.cleanup_session successfully")

        self.step.genStep("del sth module")
        del self.sth
        sys.modules.pop('sth')
        self.step.genInfo("****** Pop the sth module after release ******")

    def configOspfOnSp(self, sp_ospf_conf_data):
        """
        Configures the OSPF on the Ecorg appliance.
        :param sp_ospf_conf_data:
        e.g: self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                       'sp': self.sp_b,
                                       'rtr_id': self.default_segment_rtr_id,
                                       'area': self.ospf_area,
                                       'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[0]),
                                       'neighbors_cnt': 5,
                                       'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 2,
                                                                      self.ecvb_lan0_vlan_ids[6]: 3}},
                                      {'segment': self.red_segment,
                                       'sp': self.sp_b,
                                       'rtr_id': self.red_segment_rtr_id,
                                       'area': self.ospf_area,
                                       'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[1]),
                                       'neighbors_cnt': 5,
                                       'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[1]: 5}}]

        :return:
        """
        for loop_cnt, conf_data in enumerate(sp_ospf_conf_data):
            rtr_id = conf_data['rtr_id']
            area = conf_data['area'] if 'area' in conf_data else ('0.0.0.0')
            segment = conf_data['segment']
            sp = conf_data['sp']
            interface = conf_data['interface']
            peer_ips = self.preparePeerIps(conf_data['no_of_neighbors_on_vlan_id'])
            conf_data['peer_ips'] = peer_ips
            self.step.genStep('Configure OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
            if self.config_custom_ospf_rtmaps:
                redist_map = self.custom_ospf_outbound_rtmaps[loop_cnt]
            elif self.config_mix_of_default_and_custom_ospf_rtmaps:
                redist_map = self.default_ospf_rtmap if (loop_cnt % 2) else self.custom_ospf_outbound_rtmaps[loop_cnt]
            else:
                redist_map = self.default_ospf_rtmap
            rest_data = {"redistMapToOSPF": redist_map, "enable": True, "routerId": rtr_id}
            segment_id = self.get_segment_id(segment)
            self.step.genInfo("OSPF config data on %s: %s" % (sp['name'], rest_data))
            appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)
            self.addOspfAreaOnSp(sp, segment, area)
            self.addOspfInterfaceOnSp(sp, interface=interface, segment=segment, area=area)

    def removeOspfOnSp(self, sp_ospf_conf_data):
        """
        Removes OSPF interface, area and then disables OSPF on Ecorg appliance.
        :param sp_ospf_conf_data:
                we can use same data used for the method configOspfOnSp
        :return:
        """
        if sp_ospf_conf_data:
            for conf_data in sp_ospf_conf_data:
                segment = conf_data['segment']
                sp = conf_data['sp']
                self.deleteOspfInterfaceOnSp(sp, segment)
                self.deleteAreasOnSp(sp, segment)
                segment_id = self.get_segment_id(segment)
                self.step.genStep('Disable OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
                rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, sp)
                rest_data['enable'] = False
                if 'routerId' not in list(rest_data.keys()):
                    rest_data['routerId'] = ('0.0.0.0')
                appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)

    def addOspfAreaOnSp(self, sp, segment='Default', area=('0.0.0.0'), area_type=0, redist=True, summary=True, trans_role=0):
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
        self.step.genStep('Configure OSPF Area %s on the %s segment on the appliance %s' % (area, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        rest_data[segment_id][area] = {"area_type": area_type, "redist": redist, "summary": summary, "translator_role": trans_role}
        self.step.genInfo("OSPF areas config data on %s: %s" % (sp['name'], rest_data))
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)

    def deleteAreasOnSp(self, sp, segment='Default', areas=None):
        """
        Deletes the ospf areas on the ecorg appliance.
        :param sp:
        :param segment:
        :param areas: list of areas to be deleted, if this parameter is not passed it deletes all the areas.

        :return:
        """
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        if not rest_data[segment_id]:
            self.step.genInfo('No areas present.')
            return
        if areas:
            self.step.genStep('Deleting the areas "%s" on the %s segment on the appliance %s.' % (areas, segment, sp['name']))
            for area in areas:
                rest_data[segment_id].pop(area, None)
        else:
            self.step.genStep('Deleting all the Areas on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data[segment_id] = {}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)

    def addOspfInterfaceOnSp(self, sp, interface, segment='Default', cost=1, area=('0.0.0.0'), auth_key='', md5_pwd='', auth_type='None', comment='',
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
        self.step.genStep('Configure OSPF interface "%s" on the %s segment on the appliance %s.' % (interface, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        rest_data[interface] = data
        self.step.genInfo("OSPF interface config data on %s: %s" % (sp['name'], rest_data))
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)

    def deleteOspfInterfaceOnSp(self, sp, segment='Default', interfaces=None):
        """
        Deletes the OSPF interface on the ecorg appliance.
        :param sp:
        :param segment:
        :param interfaces: list of interfaces, if this parameter is not passed, it will delete all the interfaces

        :return:
        """
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        if not rest_data:
            self.step.genInfo('No interfaces present.')
            return
        if interfaces:
            self.step.genStep('Deleting the OSPF interfaces "%s" on the %s segment on the appliance %s.' % (interfaces, segment, sp['name']))
            for interface in interfaces:
                rest_data.pop(interface, None)
        else:
            self.step.genStep('Deleting all the OSPF interfaces on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data = {}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)

    def verifyOspfNeighborsStateOnSp(self, time_out=180):
        """
        Verifies all the OSPF neighbors state is 'Full' or not on all the sps, segments based on self.sp_ospf_conf_data.
        :param time_out:
        
        :return
        """
        neighbors_state = False
        t = 0
        loop = 1
        while t < time_out:
            total_neighbors = 0
            act_result = []
            self.step.genStep('Verifying OSPF neighbors state: loop %s' % loop)
            for conf_data in self.sp_ospf_conf_data:
                sp = conf_data['sp']
                segment = conf_data['segment']
                total_neighbors += int(conf_data['neighbors_cnt'])
                act_result.extend(self.getOspfNeighborsStateOnSp(sp, segment))
            if total_neighbors <= 64 and len(act_result) == total_neighbors and set(['Full']) == set(act_result):
                neighbors_state = True
                break
            if total_neighbors > 64 and len(act_result) == 64 and set(['Full']) == set(act_result):
                neighbors_state = True
                break
            self.step.genInfo('Neighbors state: %s' % act_result)
            time.sleep(20)
            t += 20
            loop += 1
        self.step.genInfo('Neighbors state: %s' % act_result)
        assert_true(neighbors_state, 'OSPF neighbors state is not as expected on the appliance.')

    def getOspfNeighborsStateOnSp(self, sp, segment='Default', neighbor_ips=[]):
        """
        Gets the OSPF neighbors state on the ecorg appliance.
        :param sp:
        :param segment:
        :param neighbor_ips: list of neighbors ips, if this parameter is not passed, it will get the state of all th neighbors.
        
        :return neighbors_state:
        """
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % segment_id, sp)
        neighbors_state = []
        if rest_data:
            if neighbor_ips:
                self.step.genStep('Get the OSPF neighbors "%s" state on the %s segment on the appliance %s.' % (neighbor_ips, segment, sp['name']))
                neighbors = [x for x in rest_data['neighborState'] if x['ip_addr'] in neighbor_ips]
            else:
                self.step.genStep('Get all the OSPF neighbors state on the %s segment on the appliance %s.' % (segment, sp['name']))
                neighbors = [x for x in rest_data['neighborState']]
            neighbors_state = [x['neighbor_state'] for x in neighbors]
        return neighbors_state

    def verifySpOspfRoutes(self, exp_routes, retry_cnt=9):
        """
        Verifies the OSPF on routes on the ecorg applaince & on the segment based on self.sp_ospf_conf_data.
        :param exp_routes:
        :param retry_cnt:

        :return:
        """
        cnt = 1
        is_verification_pass = False
        while cnt < retry_cnt:
            self.step.genStep('Verifying OSPF routes on the SP across all the segments, loop count: %s' % cnt)
            act_routes = []
            for conf_data in self.sp_ospf_conf_data:
                act_routes.extend(self.getSpOspfRoutes(conf_data['sp'], conf_data['segment'], full_details=False))
            if all([True if x in act_routes else False for x in exp_routes]):
                is_verification_pass = True
                break
            cnt += 1
            time.sleep(20)
        self.step.genInfo('Expected OSPF routes across all the segments are: %s; Actual routes are: %s' % (exp_routes, act_routes))
        assert_true(is_verification_pass, 'Expected OSPF routes are missing on the appliance.')

    def getSpOspfRoutes(self, sp, segment='Default', full_details=False):
        """
        Gets the OSPF routes on the given Ecorg appliance and on the given segment.
        :param sp:
        :param segment:
        :param full_details:

        :return routes: ospf routes
        """
        self.step.genStep('Getting OSPF routes on the appliance %s %s segment' % (sp['name'], segment))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_ALL % segment_id, sp)
        ospf_data = [x['state'] for x in rest_data['subnets']['entries'] if x['state']['learned_ospf']]
        routes = []
        if full_details:
            details_list = ['subnet', 'next_hop', 'interface', 'state', 'metric', 'admin_distance', 'tag']
            for data in ospf_data:
                route_details = [data['prefix'], data['nextHop'], data['ifName'], data['state'], data['metric'], data['adminDistance'], data['routeTag']]
                routes.append(dict(list(zip(details_list, route_details))))
        else:
            for data in ospf_data:
                routes.append(data['prefix'])
        return routes

    def verifySpToSpOspfRedist(self, sender_sp, receiver_sp, time_out=60):
        """
        Verifies the OSPF routes redistribution from one appliance to another on the all the segments based on self.sp_ospf_conf_data.
        :param sender_sp:
        :param receiver_sp:
        :param time_out:

        :return:
        """
        t = 0
        loop_cnt = 0
        is_verification_pass = False
        while t < time_out:
            ospf_rts_on_sender_sp = []
            ospf_rts_on_receiver_sp = []
            for conf_data in self.sp_ospf_conf_data:
                segment = conf_data['segment']
                self.step.genStep('Verify the appliance %s sends its learned OSPF routes to its peer appliance %s via SD-Wan on %s segment, loop count: %s' % (sender_sp['name'], receiver_sp['name'], segment, loop_cnt))
                ospf_rts_on_sender_sp = sorted(list(set(self.getSpOspfRoutes(sender_sp, segment))))
                ospf_rts_on_receiver_sp = sorted(list(set(self.getSpOspfRoutes(receiver_sp, segment))))
                self.step.genInfo('OSPF routes on the appliance %s are %s, OSPF routes via SD-Wan on the appliance %s are %s.' % (sender_sp['name'], ospf_rts_on_sender_sp, receiver_sp['name'], ospf_rts_on_receiver_sp))
            if all([True if x in ospf_rts_on_receiver_sp else False for x in ospf_rts_on_sender_sp]):
                is_verification_pass = True
                break
            time.sleep(20)
            t += 20
            loop_cnt += 1
        assert_true(is_verification_pass, "All the OSPF routes are not redistributed from %s to %s." % (sender_sp['name'], receiver_sp['name']))

    def configBgpOnSp(self, sp_bgp_conf_data):
        """
        Configures the BGP on the Ecorg appliance.
        :param sp_bgp_conf_data:
        e.g: self.sp_bgp_conf_data = [{'segment': self.default_segment,
                                      'sp': self.sp_b,
                                      'rtr_id': self.default_segment_rtr_id,
                                      'peers_cnt': 5,
                                      'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 2,
                                                                 self.ecvb_lan0_vlan_ids[6]: 3},
                                      'sp_asn': self.sp_bgp_asn,
                                      'peer_asn': self.spirent_bgp_asn},
                                     {'segment': self.red_segment,
                                      'sp': self.sp_b,
                                      'rtr_id': self.red_segment_rtr_id,
                                      'peers_cnt': 2,
                                      'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[1]: 2},
                                      'sp_asn': self.sp_bgp_asn,
                                      'peer_asn': self.spirent_bgp_asn}]

        :return:
        """
        for conf_data in sp_bgp_conf_data:
            sp = conf_data['sp']
            segment = conf_data['segment']
            sp_asn = conf_data['sp_asn'] if 'sp_asn' in conf_data else 100
            peer_asn = conf_data['peer_asn'] if 'peer_asn' in conf_data else 200
            rtr_id = conf_data['rtr_id']
            peer_ips = self.preparePeerIps(conf_data['no_of_peers_on_vlan_id'])
            conf_data['peer_ips'] = peer_ips
            self.step.genStep('Configuring BGP on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data = {
                         "asn": sp_asn,
                         "enable": True,
                         "enable_gms_marked": False,
                         "graceful_restart_en": False,
                         "log_nbr_msgs": True,
                         "max_restart_time": 120,
                         "remote_as_path_advertise": False,
                         "rtr_id": rtr_id,
                         "stale_path_time": 150}
            segment_id = self.get_segment_id(segment)
            self.step.genInfo("BGP config data on %s: %s" % (sp['name'], rest_data))
            appliancePostBySp(RestURL.VRF_BGP_CONFIG % segment_id, rest_data, sp)
            self.addBgpPeersOnSp(sp, segment=segment, peer_ips=peer_ips, peer_asn=peer_asn)

    def preparePeerIps(self, vlan_and_no_of_devices):
        """
        prepares the list peer ips based on the given vlan and no.of. devices.
        :param vlan_and_no_of_devices:
                e.g.: vlan_and_no_of_devices = {self.ecvb_lan0_vlan_ids[0]: 2,
                                                self.ecvb_lan0_vlan_ids[6]: 3},

        :return: peer_ips:
        """
        peer_ips = []
        for vlan_id in vlan_and_no_of_devices:
            no_of_peers = int(vlan_and_no_of_devices[vlan_id])
            peer_ip = '.'.join(self.ecvb_sub_intf_ip_of_vlan_id[vlan_id].split('.')[:3]) + '.101'
            peer_ips.append(peer_ip)
            for peer in range(no_of_peers-1):
                peer_ip = str(ipaddress.ip_address(peer_ip) + 1)
                peer_ips.append(peer_ip)
        return peer_ips

    def prepareExpBgpRoutesOnSp(self):
        """
        Prepares the list of expected BGP routes based on the self.spirent_bgp_conf_prep_data.
        :param:

        :return self.exp_bgp_rts_on_sp:
        """
        prefix = str(ipaddress.ip_address(self.spirent_bgp_rts_start_val))
        total_peers = 0
        self.exp_bgp_rts_on_sp = []
        for data in self.spirent_bgp_conf_prep_data:
            for device_cnt in range(data['no_of_bgp_devices']):
                if total_peers < 64:
                    for i in range(data['no_of_routes_per_device']):
                        self.exp_bgp_rts_on_sp.append(prefix + '/32')
                        prefix = str(ipaddress.ip_address(prefix) + 1)
                total_peers += 1
        return self.exp_bgp_rts_on_sp

    def prepareExpOspfRoutesOnSp(self):
        """
        Prepares the list of expected OSPF routes based on the self.spirent_ospf_conf_prep_data.
        :param:

        :return exp_ospf_routes:
        """
        exp_ospf_routes = []
        prefix = str(ipaddress.ip_address(self.spirent_ospf_rts_start_val))
        total_neighbors = 0
        for data in self.spirent_ospf_conf_prep_data:
            max_no_of_devices = int(data['no_of_ospf_devices']) if int(data['no_of_ospf_devices']) <= 64 else 64
            for device_cnt in range(max_no_of_devices):
                if total_neighbors < 64:
                    for i in range(data['no_of_routes_per_device']):
                        exp_ospf_routes.append(prefix + '/32')
                        prefix = str(ipaddress.ip_address(prefix) + 1)
                total_neighbors += 1
        return exp_ospf_routes

    def addBgpPeersOnSp(self, sp, segment='Default', peer_ips=None, local_interface='any', peer_asn=200, peer_type='Branch', enable=True, next_hop_self=False, keep_alive_timer=30, hold_timer=90, md5_passwd='', gms_marked=False, directly_connected=True, bfd=True):
        """
        Adds the BGP peers on the given Ecorg appliance and on the given segment.
        :param sp:
        :param segment:
        :param peer_ips: list of peer ips
        :param local_interface:
        :param peer_asn:
        :param peer_type:
        :param enable:
        :param next_hop_self:
        :param keep_alive_timer:
        :param hold_timer:
        :param md5_passwd:
        :param gms_marked:
        :param directly_connected:

        :return:
        """
        self.step.genStep('Adding BGP peers %s on the %s segment on the appliance %s.' % (peer_ips, segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, sp)
        for peer_ip in peer_ips:
            if self.config_custom_bgp_rtmaps:
                rtmap_inbound = self.custom_bgp_inbound_rtmaps[self.curr_bgp_peers_cnt]
                rtmap_outbound = self.custom_bgp_outbound_rtmaps[self.curr_bgp_peers_cnt]
            elif self.config_mix_of_default_and_custom_bgp_rtmaps:
                rtmap_inbound = self.default_bgp_inbound_rtmap if (self.curr_bgp_peers_cnt % 2) else self.custom_bgp_inbound_rtmaps[self.curr_bgp_peers_cnt]
                rtmap_outbound = self.default_bgp_outbound_rtmap if (self.curr_bgp_peers_cnt % 2) else self.custom_bgp_outbound_rtmaps[self.curr_bgp_peers_cnt]
            else:
                rtmap_inbound = self.default_bgp_inbound_rtmap
                rtmap_outbound = self.default_bgp_outbound_rtmap
            new_peer_data = {
                                "self": peer_ip,
                                "enable": enable,
                                "gms_marked": gms_marked,
                                "hold": hold_timer,
                                "ka": keep_alive_timer,
                                "lcl_interface": local_interface,
                                "next_hop_self": next_hop_self,
                                "password": md5_passwd,
                                "remote_as": peer_asn,
                                "rtmap_inbound": rtmap_inbound,
                                "rtmap_outbound": rtmap_outbound,
                                "type": peer_type,
                                "directly_connected":directly_connected,
                                "bfd_desired": bfd
                               }
            self.curr_bgp_peers_cnt += 1
            rest_data[peer_ip] = new_peer_data
        self.step.genInfo("BGP neighbor config data on %s: %s" % (sp['name'], rest_data))
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, rest_data, sp)

    def removeBgpOnSp(self, sp_bgp_conf_data):
        """
        Removes BGP peers and then disables BGP on Ecorg appliance.
        :param sp_bgp_conf_data:
                we can use same data used for the method configBgpOnSp
        :return:
        """
        if sp_bgp_conf_data:
            for conf_data in sp_bgp_conf_data:
                sp = conf_data['sp']
                segment = conf_data['segment']
                self.step.genStep('Disabling BGP on the %s segment on the appliance %s.' % (segment, sp['name']))
                segment_id = str(self.get_segment_id(segment))
                self.deleteBgpPeersOnSp(sp, segment)
                bgp_rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG % segment_id, sp)
                bgp_rest_data['enable'] = False
                appliancePostBySp(RestURL.VRF_BGP_CONFIG % segment_id, bgp_rest_data, sp)

    def verifyBgpPeersStateOnSp(self, time_out=120):
        """
        Verifies the BGP Peers state on the ecorg appliance & on the segment based on self.sp_bgp_conf_data.
        :param time_out:

        :return:
        """
        peers_state = False
        t = 0
        loop = 1
        while t < time_out:
            total_peers = 0
            act_result = []
            self.step.genStep('Verifying BGP Peers state: loop %s' % loop)
            for conf_data in self.sp_bgp_conf_data:
                sp = conf_data['sp']
                segment = conf_data['segment']
                total_peers += int(conf_data['peers_cnt'])
                act_result.extend(self.getBgpPeersStateOnSp(sp, segment))
            if total_peers == len(act_result) and set(['Established']) == set(act_result):
                peers_state = True
                break
            time.sleep(20)
            t += 20
            loop += 1
        self.step.genInfo('Neighbors state: %s' % act_result)
        # Following code will be updated finally - this is just for reproducing the issue seen in jenkins run
        if not peers_state:
            logging.info("Temporary message: bgp peers_state not as expected, sleep for 600 seconds")
            time.sleep(600)
        assert_true(peers_state, 'BGP peers state is not as expected on the appliance.')

    def getBgpPeersStateOnSp(self, sp, segment='Default', peer_ips=None):
        """
        Gets the BGP peers state on the given ecorg appliance & on the given segment.
        :param sp:
        :param segment:
        :param peer_ips: list of peer ips to get the state, if this parameter is not passed, it will get the state of all the peers.

        :return peers_state:
        """
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_BGP_STATE % segment_id, sp)
        peers_state = []
        if 'neighbor' in list(rest_data.keys()):
            if peer_ips:
                self.step.genStep('Get the BGP peer "%s" state on the %s segment on the appliance %s.' % (peer_ips, segment, sp['name']))
                peers = [x for x in rest_data['neighbor']['neighborState'] if x['peer_ip'] in peer_ips]
            else:
                self.step.genStep('Get all the BGP peers state on the %s segment on the appliance %s.' % (segment, sp['name']))
                peers = [x for x in rest_data['neighbor']['neighborState']]
            peers_state = [x['peer_state_str'] for x in peers]
        return peers_state

    def deleteBgpPeersOnSp(self, sp, segment='Default', peers=None):
        """
        Deletes the BGP peers on the ecorg appliance.
        :param sp:
        :param segment:
        :param peers: list of peers to be deleted, no peers parameter is not passed, it deletes all the peers.

        :return:
        """
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, sp)
        if peers:
            self.step.genStep('Deleting the BGP peers %s on the %s segment on the appliance %s.' % (peers, segment, sp['name']))
            for peer in peers:
                rest_data.pop(peer, None)
        else:
            self.step.genStep('Deleting all the BGP peers on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data = {}
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, rest_data, sp)

    def verifySpBgpRoutes(self, exp_routes, retry_cnt=9):
        """
        Verifies the BGP routes on the ecorg appliance & on the segment based on the data self.sp_bgp_conf_data.
        :param exp_routes:
        :param retry_cnt:

        :return:
        """
        cnt = 1
        is_verification_pass = False
        while cnt < retry_cnt:
            self.step.genStep('Verifying BGP routes on the appliance across all the segments, loop count: %s' % cnt)
            act_routes = []
            for conf_data in self.sp_bgp_conf_data:
                act_routes.extend(self.getSpBgpRoutes(conf_data['sp'], conf_data['segment'], full_details=False))
            if all([True if x in act_routes else False for x in exp_routes]):
                is_verification_pass = True
                break
            cnt += 1
            time.sleep(20)
        self.step.genInfo('Expected BGP routes across all the segments are: %s; Actual routes are: %s' % (exp_routes, act_routes))
        assert_true(is_verification_pass, 'Expected BGP routes are missing on the appliance.')

    def getSpBgpRoutes(self, sp, segment='Default', full_details=False):
        """
        Gets the BGP routes on the given appliance & on the given segment.
        :param sp:
        :param segment:
        :param full_details:

        :return routes: list of BGP routes
        """
        self.step.genStep('Getting BGP routes on the appliance %s %s segment' % (sp['name'], segment))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_ALL % segment_id, sp)
        ospf_data = [x['state'] for x in rest_data['subnets']['entries'] if x['state']['learned_bgp']]
        routes = []
        if full_details:
            details_list = ['subnet', 'next_hop', 'interface', 'state', 'metric', 'admin_distance', 'tag', 'community']
            for data in ospf_data:
                route_details = [data['prefix'], data['nextHop'], data['ifName'], data['state'], data['metric'],
                                 data['adminDistance'], data['routeTag'], data['community']]
                routes.append(dict(zip(details_list, route_details)))
        else:
            for data in ospf_data:
                routes.append(data['prefix'])
        return routes

    def verifySpToSpBgpRedist(self, sender_sp, receiver_sp, time_out=60):
        """
        Verifies the BGP routes redistribution from one appliance to another appliance via SD-WAN on all the segments based on self.sp_bgp_conf_data.
        :param sender_sp:
        :param receiver_sp:
        :param time_out:

        :return:
        """
        t = 0
        loop_cnt = 1
        is_verification_pass = False
        while t < time_out:
            bgp_rts_on_sender_sp = []
            bgp_rts_on_receiver_sp = []
            for conf_data in self.sp_bgp_conf_data:
                segment = conf_data['segment']
                self.step.genStep('Verify the appliance %s sends its learned BGP routes to its peer appliance %s via SD-Wan on %s segment, loop count: %s' % (sender_sp['name'], receiver_sp['name'], segment, loop_cnt))
                bgp_rts_on_sender_sp.extend(sorted(list(set(self.getSpBgpRoutes(sender_sp, segment)))))
                bgp_rts_on_receiver_sp.extend(sorted(list(set(self.getSpBgpRoutes(receiver_sp, segment)))))
                self.step.genInfo('BGP routes on the appliance %s are %s, BGP routes via SD-Wan on the appliance %s are %s.' % (sender_sp['name'], bgp_rts_on_sender_sp, receiver_sp['name'], bgp_rts_on_receiver_sp))
            if all([True if x in bgp_rts_on_receiver_sp else False for x in bgp_rts_on_sender_sp]):
                is_verification_pass = True
                break
            time.sleep(20)
            t += 20
            loop_cnt += 1
        assert_true(is_verification_pass, "All the BGP routes are not redistributed from %s to %s." % (sender_sp['name'], receiver_sp['name']))

    def createCustomBgpInboundRtmaps(self, sp, no_of_maps=65):
        """
        creates the given no.of. custom BGP inbound route redistribution maps.
        :param sp:
        :param no_of_maps:

        :return:
        """
        self.step.genStep("Creating %s custom BGP inbound route maps" % no_of_maps)
        cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, sp)
        self.step.genInfo("BGP inbound route maps before post:%s" % cur_data)
        for i in range(no_of_maps):
            rtmap_name = 'custom_rtmap_bgp_inbound' + str(i + 1)
            self.custom_bgp_inbound_rtmaps.append(rtmap_name)
            cur_data[rtmap_name] = {
                                    "self": rtmap_name,
                                    "map_type": "bgp-inbound",
                                    "prio": {
                                        "100": {
                                            "self": 100,
                                            "comment": "",
                                            "enabled": True,
                                            "gms_marked": False,
                                            "match": {
                                                "src_proto": "bgp"
                                            },
                                            "set": {
                                                "bgp_lcl_pref": str(random.randint(1, 4294967295)),
                                                "bgp_med": str(random.randint(1, 999999999)),
                                                "action": "permit"
                                            }
                                        }
                                    }
                                }
        data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, cur_data, sp)
        self.step.genInfo("BGP inbound route maps after post:%s" % data_after_post)

    def createCustomBgpOutboundRtmaps(self, sp, no_of_maps=65):
        """
        creates the given no.of. custom BGP outbound route redistribution maps.
        :param sp:
        :param no_of_maps:

        :return:
        """
        self.step.genStep("Creating %s custom BGP outbound route maps" % no_of_maps)
        cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, sp)
        self.step.genInfo("BGP outbound route maps before post:%s" % cur_data)
        for i in range(no_of_maps):
            rtmap_name = 'custom_rtmap_bgp_outbound' + str(i + 1)
            self.custom_bgp_outbound_rtmaps.append(rtmap_name)
            cur_data[rtmap_name] = {
                                    "self": rtmap_name,
                                    "map_type": "bgp-outbound",
                                    "prio": {
                                        "100": {
                                            "self": 100,
                                            "comment": "",
                                            "enabled": True,
                                            "gms_marked": False,
                                            "match": {
                                                "src_proto": "local"
                                            },
                                            "set": {
                                                "bgp_lcl_pref": str(random.randint(1, 4294967295)),
                                                "bgp_med": str(random.randint(1, 999999999)),
                                                "action": "permit"
                                            }
                                        }
                                    }
                                }
        data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, cur_data, sp)
        self.step.genInfo("BGP outbound route maps after post:%s" % data_after_post)

    def createCustomOspfOutboundRtmaps(self, sp, no_of_maps=0):
        """
        creates the given no.of. custom OSPF outbound route redistribution maps.
        :param sp:
        :param no_of_maps:
        
        :return:
        """
        self.step.genStep("Creating %s custom OSPF outbound route maps" % no_of_maps)
        cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, sp)
        self.step.genInfo("OSPF outbound route maps before post:%s" % cur_data)
        if not no_of_maps:
            no_of_maps = len(self.segments)
        for i in range(no_of_maps):
            rtmap_name = 'custom_rtmap_ospf_outbound' + str(i + 1)
            self.custom_ospf_outbound_rtmaps.append(rtmap_name)
            cur_data[rtmap_name] = {
                                    "self": rtmap_name,
                                    "map_type": "ospf-out",
                                    "prio": {
                                        "100": {
                                            "self": 100,
                                            "comment": "",
                                            "enabled": True,
                                            "gms_marked": False,
                                            "match": {
                                                "src_proto": "local"
                                            },
                                            "set": {
                                                "ospf_tag": str(random.randint(1, 4294967295)),
                                                "metric": str(random.randint(1, 4294967295)),
                                                "action": "permit"
                                            }
                                        }
                                    }
                                }
        data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, cur_data, sp)
        self.step.genInfo("OSPF outbound route maps after post:%s" % data_after_post)

    def deleteCustomBgpInboundRtmaps(self, sp, custom_maps):
        """
        Deletes the custom bgp inbound route redistribution maps.
        :param sp:
        :param custom_maps:

        :return:
        """
        self.step.genStep("Deleting custom BGP inbound route maps")
        cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, sp)
        self.step.genInfo("BGP inbound route maps before post:%s" % cur_data)
        if [cur_data.pop(map) for map in custom_maps if custom_maps]:
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, cur_data, sp)
            self.step.genInfo("BGP inbound route maps after post:%s" % data_after_post)
        else:
            self.step.genInfo("No custom BGP inbound route maps to delete")

    def deleteCustomBgpOutboundRtmaps(self, sp, custom_maps):
        """
        Deletes the custom bgp outbound route redistribution maps.
        :param sp:
        :param custom_maps:

        :return:
        """
        self.step.genStep("Deleting custom BGP outbound route maps")
        cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, sp)
        self.step.genInfo("BGP outbound route maps before post:%s" % cur_data)
        if [cur_data.pop(map) for map in custom_maps if custom_maps]:
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, cur_data, sp)
            self.step.genInfo("BGP outbound route maps after post:%s" % data_after_post)
        else:
            self.step.genInfo("No custom BGP outbound route maps to delete")

    def deleteCustomOspfOutboundRtmaps(self, sp, custom_maps):
        """
        Deletes the custom ospf outbound route redistribution maps.
        :param sp:
        :param custom_maps:
        
        :return:
        """
        self.step.genStep("Deleting custom OSPF outbound route maps")
        cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, sp)
        self.step.genInfo("OSPF outbound route maps before post:%s" % cur_data)
        if [cur_data.pop(map) for map in custom_maps if custom_maps]:
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, cur_data, sp)
            self.step.genInfo("OSPF outbound route maps after post:%s" % data_after_post)
        else:
            self.step.genInfo("No custom OSPF outbound route maps to delete")

    def verify_bfd_session_count(self, sp, exp_session_count):
        self.collect_tunbug_nb4()
        self.step.genStep("Verify %s bfd sessions are up on appliance %s" % (exp_session_count, sp['name']))
        url = RestURL.BFD_STATE
        for i in range(12):
            logging.info("Iteration: %s of 12" % i)
            rest_data = applianceGetBySp(url, sp)
            logging.info("bfd state information on appliance %s: %s" % (sp['name'], rest_data))
            try:
                if rest_data['sessionCount'] == exp_session_count:
                    break
            except KeyError as e:
                pass
            logging.info("Wait for 10 seconds")
            time.sleep(10)
        assert_true(rest_data['sessionCount'] == exp_session_count, "Expected: %s bfd sessions, Actual: %s" % (exp_session_count, rest_data['sessionCount']))
        for i in range(12):
            bfd_sess_up_count = 0
            for bfd_session in rest_data['bfdSessions']:
                if bfd_session['stateDescription'] == 'Up':
                    bfd_sess_up_count += 1
            if bfd_sess_up_count == exp_session_count:
                break
            time.sleep(10)
        assert_true(bfd_sess_up_count == exp_session_count, "Expected: %s bfd sessions to be Up, Actual: %s" % (exp_session_count, bfd_sess_up_count))

    def collect_tunbug_nb4(self):
        time.sleep(30)
        applianceCliToShell(self.sp_b_session)
        self.sp_b_session.execute("tunbug nb4")
        self.sp_b_session.execute("cat /tmp/bfd_sessions_table")
        self.sp_b_session.execute("tunbug nb3")
        self.sp_b_session.execute("cat /tmp/bfd_vrf_table")
        self.sp_b_session.execute("tunbug nb2")
        self.sp_b_session.execute("cat /tmp/bfd_client_table")
        applianceShellToCli(self.sp_b_session)

    def tearDown(self):
        try:
            self.spirentCleanup()
            self.removeOspfOnSp(self.sp_ospf_conf_data)
            self.removeBgpOnSp(self.sp_bgp_conf_data)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
