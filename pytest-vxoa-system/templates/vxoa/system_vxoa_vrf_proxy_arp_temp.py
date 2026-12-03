from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re

class SystemVxoaVrfProxyARPTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    Template for Proxy ARP feature

    author: Anil Rao
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        try:
            self.HA_apps = self.drive_data['HA_appliances']
        except:
            pass
        self.loopbackint0 = self.drive_data['loopbacks'][0]
        self.loopbackipmask0 = self.drive_data['loopbacks'][1]
        self.loopbackip0 = self.loopbackipmask0.split("/")[0]
        self.loopbackmask0 = int(self.loopbackipmask0.split("/")[1])
        self.loopbackzone0 = self.drive_data['loopbacks'][2]
        self.loopbackvrf0 = self.drive_data['loopbacks'][3]
        self.apply_vrf_interface = self.drive_data["apply_vrf_interface"]
        self.apply_vrf_segments = self.drive_data["apply_vrf_segments"]
        self.BIO1 = self.drive_data["BIO"][0]
        self.step.genStep("Testcase specific initialization started")
        self.traffic_src = self.drive_data['traffic_src']
        self.traffic_dst = self.drive_data['traffic_dst']
        self.src_ip = self.drive_data['flow_src_ip']
        self.dst_ip = self.drive_data['flow_dst_ip']
        self.proxy_ip = self.drive_data['proxy_ip']
        self.proxy_mask = self.drive_data['proxy_mask']
        self.proxy_nw = self.drive_data['proxy_nw']
        self.orig_ip = self.drive_data['orig_ip']
        self.orig_ip_wan = self.drive_data['orig_ip_wan']
        self.proxy_ip_wan = self.drive_data['proxy_ip_wan']
        self.traffic_wanem = self.drive_data['traffic_wanem'][0]
        self.all_wanem_sess = []
        self.wanem_name = [self.traffic_wanem]
        if self.wanem_name:
            wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
            for wanem in wanems:
                if self.wanem_name[0] in wanem['name']:
                    self.wanem_sess = session.Wan_Emulator(wanem, ssh_private_key=None)
                    self.all_wanem_sess.append(self.wanem_sess)
        self.init() # Testcase specific init will override this
        self.step.genStep("Testcase specific initialization done")
        self.step.genStep("Completed Initial setup")

    def configure_proxy_arp(self, sp=None, interface=None, label_name=False, enable=True):
        """
        This method is used to configure proxy-arp on a given interface
        :param sp: appliance sp
        :param interface: Interface or Label name
        :param label_name: False if we intend to use interface to configure proxy-arp, True if we use label to configure proxy-arp
        :param enable: if True configures proxy-arp. Else disables the proxy-arp
        :return: None
        """
        self.step.genStep("Configure Proxy ARP")
        if sp is None:
            sp = self.sp1
        if not label_name:
            assert interface is not None, "interface name can't be None"
            self.spsession[sp['name']].execute("conf t")
            if enable:
                self.spsession[sp['name']].execute("proxy-arp {}".format(interface))
            else:
                self.spsession[sp['name']].execute("no proxy-arp {}".format(interface))
            self.spsession[sp['name']].execute("write mem")
            self.spsession[sp['name']].execute("exit")
        else:
            label = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
            wan_labels = []
            lan_labels = []
            if 'wan' in label.keys():
                for i in label['wan'].values():
                    wan_labels.append(i['name'])
            if 'lan' in label.keys():
                for i in label['lan'].values():
                    lan_labels.append(i['name'])
            label_names = wan_labels + lan_labels
            assert interface in label_names, "label name not found"
            self.spsession[sp['name']].execute("conf t")
            if enable:
                self.spsession[sp['name']].execute("proxy-arp {}".format(interface))
            else:
                self.spsession[sp['name']].execute("no proxy-arp {}".format(interface))
            self.spsession[sp['name']].execute("write mem")
            self.spsession[sp['name']].execute("exit")

    def verify_proxy_arp(self, sp=None, interface=None, status=True):
        """
        This method is used for verifying proxy-arp on a specified interface
        Command: show proxy-arp lan0
        :param sp: appliance sp
        :param interface: interface on which the proxy-arp status is verified
        :param status: if True check for Enabled, else check for Disabled
        :return: None
        """
        self.step.genStep("Verify Proxy ARP")
        if sp is None:
            sp = self.sp1
        assert interface is not None, "interface can't be None"
        out = self.spsession[sp['name']].execute("show proxy-arp {}".format(interface))
        self.step.genStep("proxy-arp output: {}".format(out))
        if status:
            res = re.search(r'{}\s+Enabled'.format(interface), out)
            if res:
                return True
            else:
                return False
        else:
            res = re.search(r'{}\s+Disabled'.format(interface), out)
            if res:
                return True
            else:
                return False

    def validate_arp_entry(self, tg=None, ip=None, mac=None):
        '''
        This method is used for validating proxy-arp for a specified IP address
        Command: arp -a
        :param tg: source tg
        :param ip: destination interface IP for which proxy-arp needs to be verified
        :param mac: proxy ARPed MAC address for interface IP specified
        :return: True if proxy-arp is resolved, False if proxy-arp is not resolved
        '''
        self.flag = True
        if tg is None:
            tg = self.traffic_src1
        try:
            tgs = createSpecificTgInfos([tg], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.out = self.traffic_sess.execute("arp -a")
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        act_mac = re.findall("\w+:\w+:\w+:\w+:\w+:\w+", self.out)
        self.step.genInfo("Actual Mac from Arp Table: %s" % act_mac)
        self.step.genInfo("Expected Mac :%s" % mac)
        if "({}) at {}".format(ip, mac) not in self.out:
            self.flag = False

        self.step.genStep("Validate Arp Result: %s" % self.flag)
        return self.flag



    def validate_arp_entry_wanem(self, wanem_session=None, ip=None, mac=None):
        '''
        This method is used for validating proxy-arp for a specified IP address in wanem
        Command: arp -a
        :param wanem_session: wanem session
        :param ip: destination interface IP for which proxy-arp needs to be verified
        :param mac: proxy ARPed MAC address for interface IP specified
        :return: True if proxy-arp is resolved, False if proxy-arp is not resolved
        '''
        self.flag = True
        if wanem_session is None:
            wanem_session = self.all_wanem_sess[0]
        try:
            self.out = wanem_session.execute("arp -a")
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))

        act_mac = re.findall("\w+:\w+:\w+:\w+:\w+:\w+", self.out)
        self.step.genInfo("Actual Mac from Arp Table: %s" % act_mac)
        self.step.genInfo("Expected Mac :%s" % mac)

        if "({}) at {}".format(ip, mac) not in self.out:
            self.flag = False
        return self.flag

    def flush_arp_entry(self, tg=None, ip=None):
        '''
        This method is used for flushing out arp entry for a specified IP address
        Command: ip -s -s neigh flush <redacted-ip>
        :param tg: source tg
        :param ip: destination interface IP for which arp entry needs to be flushed out
        :return: None
        '''
        if tg is None:
            tg = self.traffic_src1
        assert ip is not None, "ip address can't be None"
        try:
            tgs = createSpecificTgInfos([tg], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.out = self.traffic_sess.execute("ip -s -s neigh flush {}".format(ip))
            self.step.genStep("output: \n{}".format(self.out))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

    def get_mac_from_interface(self, sp=None, interface=None):
        '''
        This method is used to fetch MAC address of specified interface of sp
        Command: ifconfig lan0
        :param sp: appliance sp
        :param interface: interface for which mac address needs to be fetched
        :return: MAC address of interface
        '''
        if sp is None:
            sp = self.sp1
        assert interface is not None, "interface can't be None"
        self.spa_session = ApplianceSession(sp, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        output = self.spa_session.execute("ifconfig {}".format(interface))
        self.spa_session.close()

        #match = re.search(r'HWaddr\s+(([0-9a-fA-F]{2}\:){5}[0-9a-fA-F]{2})', output)
        match = re.search(r'(([0-9a-fA-F]{2}\:){5}[0-9a-fA-F]{2})', output)
        mac_address = match.groups(0)[0]
        self.step.genStep("MAC address fetched: {}".format(mac_address))
        return mac_address

    def change_tg_ip_mask(self, tg=None, interface=None, orig_ip=None, new_ip=None, orig_mask=None, new_mask=None, ip_change=False, mask_change=False):
        '''
        This method is used to change the tg IP and mask
        :param tg: source tg
        :param interface: tg interface name eg. eth1
        :param orig_ip: Original IP of interface
        :param new_ip: ip address to be changed in tg
        :param orig_mask: Original Netmask in tg
        :param new_mask: Netmask to be changed in tg
        :param ip_change: if True, change the IP
        :param mask_change: if True, change the mask
        :return: None
        '''
        self.flag = True
        if tg is None:
            tg = self.traffic_src1
        assert interface is not None, "interface can't be None"
        if ip_change:
            assert orig_ip is not None, "Original IP address can't be None"
            assert new_ip is not None, "New IP address can't be None"
        if mask_change:
            assert orig_mask is not None, "Original mask can't be None"
            assert new_mask is not None, "New mask can't be None"
        try:
            tgs = createSpecificTgInfos([tg], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.traffic_sess.execute("cd /etc/sysconfig/network-scripts/")
            if ip_change:
                self.traffic_sess.execute("sed -i 's/IPADDR={0}/IPADDR={1}/g' /etc/sysconfig/network-scripts/ifcfg-{2}".format(orig_ip, new_ip, interface))
            if mask_change:
                self.traffic_sess.execute("sed -i 's/NETMASK={0}/NETMASK={1}/g' /etc/sysconfig/network-scripts/ifcfg-{2}".format(orig_mask, new_mask, interface))
            self.traffic_sess.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

    def change_wanem_ip_mask(self, wanem_session=None, interface=None, orig_ip=None, new_ip=None, orig_mask=None, new_mask=None, ip_change=False, mask_change=False):
        '''
        This method is used to change the tg IP and mask
        :param wanem_session: wanem session
        :param interface: wanem interface name eg. eth1
        :param orig_ip: Original IP of interface
        :param new_ip: ip address to be changed in wanem
        :param orig_mask: Original Netmask in wanem
        :param new_mask: Netmask to be changed in wanem
        :param ip_change: if True, change the IP
        :param mask_change: if True, change the mask
        :return: None
        '''
        self.flag = True
        if wanem_session is None:
            wanem_session = self.all_wanem_sess[0]
        assert interface is not None, "interface can't be None"
        if ip_change:
            assert orig_ip is not None, "Original IP address can't be None"
            assert new_ip is not None, "New IP address can't be None"
        if mask_change:
            assert orig_mask is not None, "Original mask can't be None"
            assert new_mask is not None, "New mask can't be None"
        try:
            wanem_session.execute("cd /etc/sysconfig/network-scripts/")
            if ip_change:
                wanem_session.execute("sed -i 's/IPADDR={0}/IPADDR={1}/g' /etc/sysconfig/network-scripts/ifcfg-{2}".format(orig_ip, new_ip, interface))
            if mask_change:
                wanem_session.execute("sed -i 's/NETMASK={0}/NETMASK={1}/g' /etc/sysconfig/network-scripts/ifcfg-{2}".format(orig_mask, new_mask, interface))
            wanem_session.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))

    def addFirewallZones(self,zone):
        self.step.genStep("Add firewall zones: %s." % zone)
        next_id=getGmsRestSession("zones/nextId")
        n_id = next_id['nextId']
        zones_dict= {n_id:{'name':zone}}
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)
