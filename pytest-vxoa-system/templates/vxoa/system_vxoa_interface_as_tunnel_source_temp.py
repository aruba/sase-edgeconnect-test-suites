import time
import os, sys
from api.common.gms_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from templates.vxoa.system_vxoa_ipv6_slaac_temp import SystemVxoaIPv6SlaacTemp
from templates.vxoa.system_vxoa_vrrp_temp_esw_1463 import SystemVxoaVRRPTempESW1463
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp

class InterfaceAsTunnelSourceTemp(SystemVxoaIPv6SlaacTemp, SystemVxoaVRRPTempESW1463):
    """
    :Template for ESW-921: Interface as Tunnel Source and Dora Process Restart Automation Test Cases
    author: nikhitha
    """
    def init(self):
        pass #to be overloaded in the individual test cases


    def setUp(self):
        """
        :Initializes and sets up required sessions and variables for the test cases.

        :params:

        :return:
        """
        self.step = StepGenerator(self.__class__.__doc__)
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()
        self.wan_labels = GmsRest().getWANLabels()
        self.wanem_sess = createWanemCliSession(0)
        self.wanem_name = self.wanem_sess.session['name']
        self.wanem_mgmt_addr = self.wanem_sess.session['mgmt_addr']
        self.wanem_login = self.wanem_sess.session['login']
        self.wanem_passwd = self.wanem_sess.session['password']
        self.ecva_tunnel_mpls1 = ""
        self.ecva_tunnel_mpls2 = ""
        self.flow_count = 1
        self.ports = ['0']
        self.flow_index = 0
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.base_vrfs = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                          "Default", "Default"]
        self.base_zones = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                           "Default", "Default"]
        self.init()
        self.tb_name_prefix = ApMgmGlobals.getTestbed().testbed['name']
        if self.tgs_name:
            self.src_tg_fullname = self.tb_name_prefix + '-' + self.src_tg
            self.dst_tg_fullname = self.tb_name_prefix + '-' + self.dst_tg
            self.tgs_name = [self.src_tg_fullname, self.dst_tg_fullname]
            self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass

    def extra1(self):
        #Hook the 'extra' method for adding extra operations.
        pass

    def extra2(self):
        #Hook the 'extra' method for adding extra operations.
        pass

    def restore(self):
        #Hook the 'restore' method for adding additional operations after testing.
        pass

    def configDhcpd(self):
        """
        Configure dhcpd service on the wanem.

        :params:

        :return:
        """

        self.step.genStep("Stop dhcpd service on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl stop dhcpd")

        self.step.genStep("Backup dhcpd.conf on %s with .bak extention appended to the same file name" % self.wanem_name)
        self.wanem_sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")

        file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__)
        from_file = "%s/setup_wanem_dhcpd.conf" % file_path
        to_file = "/etc/dhcp/dhcpd.conf"

        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.wanem_name, to_file))
        cmd1 = "sshpass -p %s scp -r %s %s@%s:%s" % (
            self.wanem_passwd, from_file, self.wanem_login, self.wanem_mgmt_addr, to_file)
        exit_status1 = os.system(cmd1)
        if exit_status1:  # Non-zero exit status means copying has failed
            logger.error("Copying file %s to %s as %s failed" % (from_file, self.wanem_name, to_file))
            logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status1))
            sys.exit(1)

        self.step.genStep("Start dhcpd service on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl start dhcpd")
        dhcpd_status = self.wanem_sess.execute("systemctl status dhcpd")
        self.step.genInfo("dhcpd status on %s is: %s" % (dhcpd_status, self.wanem_name))
        if "Active: active (running)" not in dhcpd_status:
            logger.error("Failed to start dhcpd on %s" % self.wanem_name)
            sys.exit(1)

    def removeDhcpd(self):
        """
        Remove dhcpd service on the wanem.

        :params:

        :return:
        """

        self.step.genStep("Stop dhcpd, dhcpd6b and radvd services on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl stop dhcpd")

        self.step.genStep("Restore original dhcpd.conf on %s using backup files" % self.wanem_name)
        self.wanem_sess.execute("mv -f /etc/dhcp/dhcpd.conf.bak /etc/dhcp/dhcpd.conf")


    def configDhcpd6Radvd(self):
        """
        Configure dhcpd6 and radvd services on the wanem.

        :params:

        :return:
        """

        self.step.genStep("Stop dhcpd6 and radvd services on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl stop dhcpd6")
        self.wanem_sess.execute("systemctl stop radvd")

        self.step.genStep("Backup dhcpd.conf, dhcpd6.conf and radvd.conf on %s with .bak extention appended to the same file name" % self.wanem_name)
        self.wanem_sess.execute("mv -f /etc/dhcp/dhcpd6.conf /etc/dhcp/dhcpd6.conf.bak")
        self.wanem_sess.execute("mv -f /etc/radvd.conf /etc/radvd.conf.bak")

        file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__)
        from_file = "%s/setup_wanem_dhcpd6.conf" % file_path
        to_file = "/etc/dhcp/dhcpd6.conf"

        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.wanem_name, to_file))
        cmd2 = "sshpass -p %s scp -r %s %s@%s:%s" % (
            self.wanem_passwd, from_file, self.wanem_login, self.wanem_mgmt_addr, to_file)
        exit_status2 = os.system(cmd2)
        if exit_status2:  # Non-zero exit status means copying has failed
            logger.error("Copying file %s to %s as %s failed" % (from_file, self.wanem_name, to_file))
            logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status2))
            sys.exit(1)

        from_file = "%s/setup_wanem_radvd.conf" % file_path
        to_file = "/etc/radvd.conf"

        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.wanem_name, to_file))
        cmd3 = "sshpass -p %s scp -r %s %s@%s:%s" % (
            self.wanem_passwd, from_file, self.wanem_login, self.wanem_mgmt_addr, to_file)
        exit_status3 = os.system(cmd3)
        if exit_status3:  # Non-zero exit status means copying has failed
            logger.error("Copying file %s to %s as %s failed" % (from_file, self.wanem_name, to_file))
            logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status3))
            sys.exit(1)

        self.step.genStep("Start dhcpd6 and radvd services on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl start dhcpd6")
        dhcpd6_status = self.wanem_sess.execute("systemctl status dhcpd6")
        self.step.genInfo("dhcpd6 status on %s is: %s" % (dhcpd6_status, self.wanem_name))
        if "Active: active (running)" not in dhcpd6_status:
            logger.error("Failed to start dhcpd6 on %s" % self.wanem_name)
            sys.exit(1)

        self.wanem_sess.execute("systemctl start radvd")
        radvd_status = self.wanem_sess.execute("systemctl status radvd")
        self.step.genInfo("radvd status on %s is: %s" % (radvd_status, self.wanem_name))
        if "Active: active (running)" not in radvd_status:
            logger.error("Failed to start radvd on %s" % self.wanem_name)
            sys.exit(1)

    def removeDhcpd6Radvd(self):
        self.step.genStep("Stop dhcpd6 and radvd services on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl stop dhcpd6")
        self.wanem_sess.execute("systemctl stop radvd")

        self.step.genStep("Restore original dhcpd6.conf and radvd.conf on %s using backup files" % self.wanem_name)
        self.wanem_sess.execute("mv -f /etc/dhcp/dhcpd6.conf.bak /etc/dhcp/dhcpd6.conf")
        self.wanem_sess.execute("mv -f /etc/radvd.conf.bak /etc/radvd.conf")

    def configWanemDhcpdServices(self, intf_mode):
        """
        Configure dhcpd, dhcpd6 and radvd services on the wanem based on the specified interface mode.

        :params: intf_mode: the WAN0 interface mode of the appliance

        :return:
        """
        if intf_mode == 'dhcpv4':
            self.configDhcpd()
        elif intf_mode == 'dhcpv6' or intf_mode == 'slaac':
            self.configDhcpd6Radvd()
        elif intf_mode == 'dhcpv4_dhcpv6' or intf_mode == 'dhcpv4_slaac':
            self.configDhcpd()
            self.configDhcpd6Radvd()

    def removeWanemDhcpdServices(self, intf_mode):
        """
        Remove dhcpd, dhcpd6 and radvd services on the wanem based on the specified interface mode.

        :params: intf_mode: the WAN0 interface mode of the appliance

        :return:
        """
        if intf_mode == 'dhcpv4':
            self.removeDhcpd()
        elif intf_mode == 'dhcpv6' or intf_mode == 'slaac':
            self.removeDhcpd6Radvd()
        elif intf_mode == 'dhcpv4_dhcpv6' or intf_mode == 'dhcpv4_slaac':
            self.removeDhcpd()
            self.removeDhcpd6Radvd()

    def enableDisableRestartDhcp(self, sp, enable=True):
        """
        Enable or Disable the Restart DHCP option on the appliance.

        :params: sp: the appliance to enable Restart DHCP on.
        :params: enable: True to enable Restart DHCP, False to disable.

        :return:
        """
        self.step.genStep("Retrieve current Appliance System details")
        rest_data = applianceGetBySp(RestURL.SYSTEM, self.sps[0])
        self.step.genInfo("Current Appliance System details: %s" % rest_data)

        rest_data['restart_on_nh_unreachable'] = enable

        ret = appliancePostBySp(RestURL.SYSTEM, rest_data, self.sps[0])
        assert_equal(ret, 'System settings successfully applied.')
        self.step.genInfo("Restart DHCP enabled successfully.")

    def getTunnelInfo(self, tunnel_name):
        """
        Retrieve tunnel ID and local IP address for the specified tunnel from the appliance shell

        :params: tunnel_name: the name of the tunnel to retrieve information for.

        :return: tun_id: the ID of the tunnel
        :return: tun_local_ip: the local IP address of the tunnel
        """

        self.step.genStep("Login to Appliance CLI and retrieve tunnel information")
        get_tunnel_det = self.spsessions[0].execute("show tunnel %s" % tunnel_name)
        self.step.genInfo("Tunnel Details:\n%s" % get_tunnel_det)
        tunnel = {}
        get_tunnel_det = get_tunnel_det.split('\n')
        for item in get_tunnel_det:
            items = item.split(':',1)
            if len(items) == 2:
                tunnel[items[0].strip()] = items[1].strip()
        tun_id = tunnel['Tunnel ID']
        tun_local_ip = tunnel['Local IP address']
        return tun_id, tun_local_ip

    def getNatDStatus(self, tunnel_name):
        """
        Retrieve the NAT-D status for the specified tunnel from the appliance shell

        :params: tunnel_name: the name of the tunnel to retrieve NAT-D status for.

        :return: tun_natd_status: the NAT-D status of the tunnel
        """
        self.step.genStep("Login to Appliance CLI and retrieve NAT-D status for the tunnel")
        get_ipsec_det = self.spsessions[0].execute("show tunnel %s ipsec natd" % tunnel_name)
        self.step.genInfo("NAT-D Details:\n%s" % get_ipsec_det)
        tunnel_natd = {}
        get_ipsec_det = get_ipsec_det.split('\n')
        for item in get_ipsec_det:
            items = item.split(':')
            if len(items) == 2:
                tunnel_natd[items[0].strip()] = items[1].strip()
        tun_natd_status = tunnel_natd['NATD state']
        return tun_natd_status

    def change_last_ip_octet(self):
        """
        Change the last octet of the ECVA-WAN0 IP address.

        :params:

        :return: new_ip: the modified IP address with the last octet modified
        """
        ip = self.tb_params['ECVA-WAN0']
        ip_parts = ip.split('.')
        ip_parts[-1] = '30'  # Change last octet to 30
        new_ip = '.'.join(ip_parts)
        return new_ip

    def bringDownUpWanemInterface(self, ip_mode):
        """
        Bring down and up the Wanem interface and verify DHCP/SLAAC packets are seen on the tcpdump of the appliance WAN0 interface.

        :params: ip_mode: the WAN0 IP mode of the appliance

        :return:
        """
        if ip_mode == 'static':
            new_ip = self.change_last_ip_octet()
            self.config_static_ip_on_wan_intf(sp=self.sps[0], ip=new_ip, nexthop=self.tb_params["ECVA-WAN0-NEXTHOP"], wan_intf='wan0', version=4, label='MPLS1')
            self.step.genStep("Wait for tunnels to come up")
            time.sleep(200)
        else:
            self.step.genStep("Login to wanem and bring down the interface")
            self.wanem_sess.execute("ifconfig eth1 down")
            self.step.genStep("Wait for the interface to go down")
            time.sleep(250)

            self.step.genStep("Start tcpdump on the appliance WAN0 interface")
            applianceCliToShell(self.spsessions[0])
            self.spsessions[0].execute("killall tcpdump")
            if ip_mode == 'dhcpv4':
                self.spsessions[0].execute("tcpdump -i wan0 port 67 or port 68 -v > /tmp/p921.pcap &")
                words = ['Discover', 'Offer', 'Request', 'ACK']
            elif ip_mode == 'dhcpv6':
                self.spsessions[0].execute("tcpdump -i wan0 port 546 or port 547 -v > /tmp/p921.pcap &")
                words = ['dhcp6 solicit', 'dhcp6 advertise', 'dhcp6 request', 'dhcp6 reply']
            elif ip_mode == 'slaac':
                self.spsessions[0].execute("tcpdump -i wan0 icmp6 and '(ip6[40] == 133 or ip6[40] == 134)' -v > /tmp/p921.pcap &")
                words = ['router advertisement']
            elif ip_mode == 'dhcpv4_dhcpv6':
                self.spsessions[0].execute("tcpdump -i wan0 port 67 or port 68 or port 546 or port 547 -v > /tmp/p921.pcap &")
                words = ['dhcp6 solicit', 'dhcp6 advertise', 'dhcp6 request', 'dhcp6 reply', 'Discover', 'Offer', 'Request', 'ACK']
            elif ip_mode == 'dhcpv4_slaac':
                self.spsessions[0].execute("tcpdump -i wan0 port 67 or port 68 or '(icmp6 and (ip6[40] == 133 or ip6[40] == 134))' -v > /tmp/p921.pcap &")
                words = ['Discover', 'Offer', 'Request', 'ACK', 'router advertisement']

            self.step.genStep("Bring up the wanem interface")
            self.wanem_sess.execute("ifconfig eth1 up")
            self.step.genStep("Wait for the interface to come up")
            time.sleep(400)

            self.spsessions[0].execute("killall tcpdump")
            self.step.genStep("Verify DHCP/SLAAC packets are seen on the tcpdump of the appliance WAN0 interface")
            res = self.spsessions[0].execute("cat /tmp/p921.pcap")
            self.step.genInfo("Tcpdump Output:\n%s" % res)
            for word in words:
                assert_true(word in res)
            self.step.genStep("Clean up the tcpdump file")
            self.spsessions[0].execute("rm -f /tmp/p921.pcap")
            applianceShellToCli(self.spsessions[0])


    def InterfaceAsTunnelSourceTemp(self):
        self.before()

        self.ecva_tunnel_mpls1 = applianceGetBySp(RestURL.TUNNEL_ALIASES_ID % 'MPLS1', self.sps[0])[0]['alias']
        self.ecva_tunnel_mpls2 = applianceGetBySp(RestURL.TUNNEL_ALIASES_ID % 'MPLS2', self.sps[0])[0]['alias']

        initial_tunnel_id_mpls1, initial_appliance_ip_mpls1 = self.getTunnelInfo(self.ecva_tunnel_mpls1)
        self.step.genInfo("Tunnel %s: " % self.ecva_tunnel_mpls1)
        self.step.genInfo("Initial Tunnel ID: %s" % initial_tunnel_id_mpls1)
        self.step.genInfo("Initial Appliance IP: %s" % initial_appliance_ip_mpls1)

        #self.extra1()
        initial_tunnel_id_mpls2 = None
        initial_appliance_ip_mpls2 = None
        if self.intf_mode in ['dhcpv4_dhcpv6', 'dhcpv4_slaac']:
            initial_tunnel_id_mpls2, initial_appliance_ip_mpls2 = self.getTunnelInfo(self.ecva_tunnel_mpls2)
            self.step.genInfo("Tunnel %s: " % self.ecva_tunnel_mpls2)
            self.step.genInfo("Initial Tunnel ID: %s" % initial_tunnel_id_mpls2)
            self.step.genInfo("Initial Appliance IP: %s" % initial_appliance_ip_mpls2)

        self.resetFlows(spsessions=[self.spsessions[0]])
        self.sendallTraffic(src_ip=self.tb_params[self.src_tg + '-ETH1'], dst_ip=self.tb_params[self.dst_tg + '-ETH1'], src=self.src_tg, dst=self.dst_tg)
        self.verifyFlowsCount(self.flow_count, src_ip=self.tb_params[self.src_tg + '-ETH1'], dst_ip=self.tb_params[self.dst_tg + '-ETH1'], sp=self.sps[0])
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params[self.src_tg + '-ETH1'], dst_ip=self.tb_params[self.dst_tg + '-ETH1'], port="0", sp=self.sps[0], multiple_details=True, expected_flow_details=self.expected_flow_details))
        self.abortTraffic(only_source=True)

        self.bringDownUpWanemInterface(self.intf_mode)

        new_tunnel_id_mpls1, new_appliance_ip_mpls1 = self.getTunnelInfo(self.ecva_tunnel_mpls1)
        self.step.genInfo("Tunnel %s: " % self.ecva_tunnel_mpls1)
        self.step.genInfo("Initial Tunnel ID: %s" % initial_tunnel_id_mpls1)
        self.step.genInfo("Initial Appliance IP: %s" % initial_appliance_ip_mpls1)
        self.step.genInfo("New Tunnel ID: %s" % new_tunnel_id_mpls1)
        self.step.genInfo("New Appliance IP: %s" % new_appliance_ip_mpls1)

        assert_equal(initial_tunnel_id_mpls1, new_tunnel_id_mpls1)
        self.step.genInfo("Tunnel ID is retained after re-ip.")
        assert_equal(self.getNatDStatus(self.ecva_tunnel_mpls1), 'Completed')
        self.step.genInfo("NAT-D status is Completed after re-ip.")

        #self.extra2()
        if self.intf_mode in ['dhcpv4_dhcpv6', 'dhcpv4_slaac']:
            new_tunnel_id_mpls2, new_appliance_ip_mpls2 = self.getTunnelInfo(self.ecva_tunnel_mpls2)
            self.step.genInfo("Tunnel %s: " % self.ecva_tunnel_mpls2)
            self.step.genInfo("Initial Tunnel ID: %s" % initial_tunnel_id_mpls2)
            self.step.genInfo("Initial Appliance IP: %s" % initial_appliance_ip_mpls2)
            self.step.genInfo("New Tunnel ID: %s" % new_tunnel_id_mpls2)
            self.step.genInfo("New Appliance IP: %s" % new_appliance_ip_mpls2)

            assert_equal(initial_tunnel_id_mpls2, new_tunnel_id_mpls2)
            self.step.genInfo("Tunnel ID is retained after re-ip.")
            assert_equal(self.getNatDStatus(self.ecva_tunnel_mpls2), 'Completed')
            self.step.genInfo("NAT-D status is Completed after re-ip.")

        self.resetFlows(spsessions=[self.spsessions[0]])
        self.sendallTraffic(src_ip=self.tb_params[self.src_tg + '-ETH1'], dst_ip=self.tb_params[self.dst_tg + '-ETH1'], src=self.src_tg, dst=self.dst_tg)
        self.verifyFlowsCount(self.flow_count, src_ip=self.tb_params[self.src_tg + '-ETH1'], dst_ip=self.tb_params[self.dst_tg + '-ETH1'], sp=self.sps[0])
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params[self.src_tg + '-ETH1'], dst_ip=self.tb_params[self.dst_tg + '-ETH1'], port="0", sp=self.sps[0], multiple_details=True, expected_flow_details=self.expected_flow_details))
        self.abortTraffic(only_source=True)

    def tearDown(self):
        try:
            self.restore()
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
            self.step.genStep('Close wanem session.')
            closeWanemCliSession(self.wanem_sess)
            self.step.genStep("Clear all TG Infos")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)