import lab_credentials
import time
from api.common.apmgm_dependency import *
from api.cli.configurationcli import *
from api.cli.configurationcli import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import base64
import os
import re


class SystemVxoaIPv6RaTemp(SystemVxoaVRFTemp):
    """
    Template for RA (Route Advertisement) feature testcases.
    Author: npadala
    """

    def setUp(self):
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.step = StepGenerator(self.__class__.__doc__)
        self.allspsessions = []
        self.spsession = {}
        self.gmsrest = GmsRest()
        self.sps = [ApMgmGlobals.getallAppliance()[1]]
        self.spb_lan0_ip = self.tb_params['evcb-lan0-ip']
        self.spb_lan1_ip = self.tb_params['evcb-lan1-ip']
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.interfaces = self.drive_data['dep_interfaces']
        self.ipv6_addr = self.drive_data['ipv6_addr']
        self.ipv6_addr_sub_intf = self.drive_data['ipv6_addr_sub_intf']
        self.prefix_lifetime_infinity = int(self.drive_data['prefix_valid_lifetime_range'][0].split('-')[1])
        self.ra_intf1 = self.interfaces[3]
        self.ra_intf2 = self.interfaces[4]
        self.map_cli_rest_params = {'AdvSendAdvert': 'sendadv',
                                    'AdvManagedFlag': 'managedflag',
                                    'AdvOtherConfigFlag': 'otherconfigflag',
                                    'AdvLinkMTU': 'linkmtu',
                                    'AdvCurHopLimit': 'hoplimit',
                                    'MaxRtrAdvInterval': 'maxinterval',
                                    'MinRtrAdvInterval': 'mininterval',
                                    'AdvDefaultPreference': 'routerpreference',
                                    'AdvDefaultLifetime': 'routerdeflifetime',
                                    'AdvReachableTime': 'reachabletime',
                                    'AdvRetransTimer': 'retranstimer',
                                    'prefix': 'prefix',
                                    'AdvOnLink': 'onlink',
                                    'AdvAutonomous': 'autonomous',
                                    'AdvValidLifetime': 'prefixvalidlifetime',
                                    'AdvPreferredLifetime': 'prfrdlifetime'}
        self.ra_conf = {'self': self.ra_intf1,
                        'sendadv': True,
                        'managedflag': False,
                        'otherconfigflag': True,
                        'linkmtu': 1500,
                        'maxinterval': 4,
                        'mininterval': 3,
                        'hoplimit': 255,
                        'routerpreference': "medium",
                        'routerdeflifetime': 1800,
                        'reachabletime': 30000,
                        'retranstimer': 1000,
                        'prefix_id': {"1": {"self": 1,
                                            "autonomous": True,
                                            "onlink": True,
                                            "prefix": (lab_credentials.get('ip6_0084') + "/64"),
                                            "prefixvalidlifetime": 86400,
                                            "prfrdlifetime": 14400}}}

        self.spb_init_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.tg_names = self.drive_data['tgs']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.init()
        self.patterns = self.parse_exp_tcpdump_pattern_from_ra_config(self.ra_conf)
        self.exp_prefixes = [x['prefix'] for x in self.ra_conf['prefix_id'].values()]

    # Overload the 'init' method to initialize variable
    def init(self):
        pass

    def before(self):
        pass

    def after(self):
        pass

    def extra_config(self):
        pass

    def cleanup(self):
        pass

    def SystemVxoaIPv6RaTemp(self):
        self.before()
        self.config_ra(self.sps[0], self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'], reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])
        self.extra_config()
        assert_true(self.is_radvd_service_running(self.spsession[self.sps[0]['name']]),
                    'radvd service is not running on %s.' % self.sps[0]['name'])
        self.verify_cli_sh_rtadv(self.spsession[self.sps[0]['name']], self.ra_intf1, self.ra_conf)
        self.verify_radvd_file(self.spsession[self.sps[0]['name']], self.ra_intf1, self.ra_conf)
        self.step.genStep("Verify appliance sending RA Message to Host")
        self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns)
        #self.verify_tg_ipv6_prefix(self.tgs[0], self.exp_prefixes)
        self.after()

    def config_ra(self, sp, intf, ip=None, vlan=None, enable_ra=True, managed_flag=False, other_flag=True, link_mtu=0,
                  max_interval=600, min_interval=200, hop_limit=255, rtr_pref='medium', rtr_def_lifetime=1800,
                  reachable_time=0, retrans_timer=0, prefix_options=None):
        self.sp_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.sp_deployment = copy.deepcopy(self.sp_org_deployment)

        def configure_app_ip(appIp, intf, vlan=None):
            if 'ra' not in appIp:
                appIp['ra'] = {}
            appIp['ra']['self'] = intf + ('.' + str(vlan) if vlan else '')
            appIp['ra']['hoplimit'] = hop_limit
            appIp['ra']['linkmtu'] = link_mtu
            appIp['ra']['managedflag'] = managed_flag
            appIp['ra']['maxinterval'] = max_interval
            appIp['ra']['mininterval'] = min_interval
            appIp['ra']['otherconfigflag'] = other_flag
            appIp['ra']['reachabletime'] = reachable_time
            appIp['ra']['retranstimer'] = retrans_timer
            appIp['ra']['routerdeflifetime'] = rtr_def_lifetime
            appIp['ra']['routerpreference'] = rtr_pref
            appIp['ra']['sendadv'] = enable_ra
            if prefix_options:
                appIp['ra']['prefix_id'] = prefix_options

        for modeIf in self.sp_deployment["modeIfs"]:
            if modeIf["ifName"] == intf:
                for appIp in modeIf["applianceIPs"]:
                    if ip and ip == appIp.get('ip'):
                        self.step.genStep("Configuring RA on %s interface which is having the IP %s." % (intf, ip))
                        configure_app_ip(appIp, intf)
                        break
                    elif vlan and vlan == appIp.get('vlan'):
                        self.step.genStep("Configuring RA on vlan interface %s." % (intf + '.' + str(vlan)))
                        configure_app_ip(appIp, intf, vlan)
                        break
                    elif not ip and not vlan:
                        self.step.genStep("Configuring RA on %s interface." % intf)
                        configure_app_ip(appIp, intf)
                        break
                break

        self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.sp_deployment, sp)
        self.step.genInfo("%s" % validate)
        if validate['err']:
            return validate['err']

        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)
        return True

    def disable_ra(self, sp, intf, vlan=None):
        sp_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)

        for modeIf in sp_deployment["modeIfs"]:
            if modeIf["ifName"] == intf:
                for appIp in modeIf["applianceIPs"]:
                    if vlan and vlan == appIp.get('vlan'):
                        if 'ra' not in appIp:
                            appIp['ra'] = {}
                        self.step.genStep("Disabling RA on vlan %s on %s interface." % (vlan, intf))
                        appIp['ra']['self'] = intf + '.' + str(vlan)
                        break
                    else:
                        if 'ra' not in appIp:
                            appIp['ra'] = {}
                        self.step.genStep("Disabling RA on %s interface." % intf)
                        appIp['ra']['self'] = intf
                    appIp['ra']['sendadv'] = False
                break

        self.step.genInfo("Deployment data is: %s" % sp_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, sp_deployment, sp)

    def is_radvd_service_running(self, sp_sess):
        self.step.genStep("Checking the radvd service status on %s." % sp_sess.hostname)
        applianceCliToShell(sp_sess)
        cmd_op = sp_sess.execute("ps -ax | grep radvd | grep -v grep")
        radvd_status = len(cmd_op.splitlines()) > 0
        applianceShellToCli(sp_sess)
        return radvd_status

    def is_radvd_conf_file_empty(self, sp_sess):
        self.step.genStep("Checking the radvd.conf file is empty on %s." % sp_sess.hostname)
        applianceCliToShell(sp_sess)
        cmd_op = sp_sess.execute("cat /etc/radvd.conf")
        is_radvd_conf_empty = len(cmd_op.strip()) == 0
        applianceShellToCli(sp_sess)
        return is_radvd_conf_empty

    def get_radvd_process_ids(self, sp_sess):
        self.step.genStep("Getting the radvd process ids on %s." % sp_sess.hostname)
        applianceCliToShell(sp_sess)
        cmd_op = sp_sess.execute("ps -ax | grep radvd | grep -v grep")
        radvd_pids = [x.split()[0] for x in cmd_op.splitlines()]
        applianceShellToCli(sp_sess)
        return radvd_pids

    def parse_ra_config_from_radvd_conf_file(self, sp_sess):
        self.step.genStep("Parsing the radvd configuration from the radvd.conf file on %s." % sp_sess.hostname)
        applianceCliToShell(sp_sess)
        config_str = sp_sess.execute("cat /etc/radvd.conf")
        applianceShellToCli(sp_sess)
        config_dict = {}
        interfaces = config_str.strip().split('interface ')
        for interface in interfaces[1:]:
            lines = interface.strip().split('\r\n')
            intf_name = lines[0].strip()
            config_dict[intf_name] = {"ra": {"self": intf_name}}
            prefix = None
            prefix_id = 1
            for line in lines[2:-1]:
                line = line.strip().strip(';')
                if line.startswith('prefix'):
                    prefix = line.split()[1]
                    config_dict[intf_name]["ra"]["prefix_id"] = config_dict[intf_name]["ra"].get("prefix_id", {})
                    config_dict[intf_name]["ra"]["prefix_id"][str(prefix_id)] = {"self": prefix_id, "prefix": prefix}
                    prefix_id += 1
                elif line.startswith('}'):
                    prefix = None
                elif line == '{':
                    continue
                else:
                    key, value = line.split()
                    value = int(value) if value.isdigit() else (
                        True if value == "on" else False if value == "off" else value)
                    if prefix:
                        prefix_key = str(prefix_id - 1)
                        config_dict[intf_name]["ra"]["prefix_id"][prefix_key][key] = value
                    else:
                        config_dict[intf_name]["ra"][key] = value
        return self.replace_radvd_conf_parse_dict_keys(config_dict)

    def replace_radvd_conf_parse_dict_keys(self, config_dict):
        new_dict = {}
        for key, value in config_dict.items():
            if isinstance(value, dict):
                value = self.replace_radvd_conf_parse_dict_keys(value)
            if key in self.map_cli_rest_params:
                new_dict[self.map_cli_rest_params[key]] = value
            else:
                new_dict[key] = value
        return new_dict

    def parse_exp_tcpdump_pattern_from_ra_config(self, ra_conf):
        tcpdump_pattern1 = "router advertisement"
        flags = '[none]'
        if ra_conf['managedflag'] and not ra_conf['otherconfigflag']:
            flags = '[managed]'
        elif ra_conf['otherconfigflag'] and not ra_conf['managedflag']:
            flags = '[other stateful]'
        elif ra_conf['managedflag'] and ra_conf['otherconfigflag']:
            flags = '[managed, other stateful]'

        tcpdump_pattern2 = ("hop limit %s, Flags %s, pref %s, router lifetime %ss, reachable time %sms, "
                                 "retrans timer %sms") % (ra_conf['hoplimit'], flags, ra_conf['routerpreference'],
                                                         ra_conf['routerdeflifetime'], ra_conf['reachabletime'],
                                                         ra_conf['retranstimer'])
        tcpdump_pattern3 = []
        if 'prefix_id' in ra_conf:
            for prefix in ra_conf['prefix_id'].values():
                flags = '[none]'
                if prefix['onlink'] and not prefix['autonomous']:
                    flags = '[onlink]'
                elif prefix['autonomous'] and not prefix['onlink']:
                    flags = '[auto]'
                elif prefix['onlink'] and prefix['autonomous']:
                    flags = '[onlink, auto]'
                prefix_valid_lifetime = 'infinity' if prefix['prefixvalidlifetime'] == self.prefix_lifetime_infinity else \
                    str(prefix['prefixvalidlifetime']) + 's'
                prefix_prfrd_lifetime = 'infinity' if prefix['prfrdlifetime'] == self.prefix_lifetime_infinity else \
                    str(prefix['prfrdlifetime']) + 's'
                pattern = "%s, Flags %s, valid time %s, pref. time %s" % (prefix['prefix'], flags,
                                                                            prefix_valid_lifetime,
                                                                            prefix_prfrd_lifetime)
                tcpdump_pattern3.append(pattern)
        return [tcpdump_pattern1, tcpdump_pattern2] + tcpdump_pattern3

    def verify_radvd_file(self, sp_sess, intf, exp_ra_conf):
        radvd_data = self.parse_ra_config_from_radvd_conf_file(sp_sess)
        intf_radvd_data = radvd_data.get(intf, {}).get('ra', {})
        self.step.genStep("Verifying the radvd configuration on %s." % sp_sess.hostname)
        self.step.genInfo("Actual radvd file data for the interface %s is: %s, expected data is: %s" %
                          (intf, intf_radvd_data, exp_ra_conf))
        assert_equal(intf_radvd_data, exp_ra_conf, "radvd configuration on %s is not as expected." % sp_sess.hostname)

    def verify_pattern_on_tg_tcpdump(self, tg, patterns, tg_intf='eth1', verbose=True, wait_time=30, pattern_present=True):
        tcpdump_file = "/tmp/tcpdumpTemp.log"
        cmd = 'nohup tcpdump -ni %s' % (tg_intf)
        if verbose:
            cmd = cmd + ' -vv'
        cmd = cmd + ' > %s &' % tcpdump_file
        self.step.genInfo("Start tcpdump using the cmd: %s" % cmd)
        tg['tgsess'].execute(cmd)
        time.sleep(wait_time)

        self.step.genInfo("Kill tcpdump")
        tg['tgsess'].execute('killall -2 tcpdump')
        time.sleep(2)
        cmd_op = tg['tgsess'].execute('cat %s' % tcpdump_file)

        self.step.genInfo("The tcpdump output is: %s" % cmd_op)
        tg['tgsess'].execute("rm -f %s" % tcpdump_file)
        if pattern_present:
            self.step.genStep("Verifying the patterns '%s' present on the tcpdump "
                              "output on %s on the interface %s." % (patterns, tg['name'], tg_intf))
            for pattern in patterns:
                self.step.genInfo("Checking the pattern '%s' on the tcpdump output." % pattern)
                assert_true(pattern in cmd_op, "Pattern '%s' not found on '%s' tcpdump"
                                               " on the interface '%s'." % (pattern, tg['name'], tg_intf))
        else:
            self.step.genStep("Verifying the patterns '%s' not present on the tcpdump "
                              "output on %s on the interface %s." % (patterns, tg['name'], tg_intf))
            for pattern in patterns:
                self.step.genInfo("Checking the pattern '%s' not present on the tcpdump output." % pattern)
                assert_true(pattern not in cmd_op, "Pattern '%s' found on '%s' tcpdump"
                                                  " on the interface '%s'." % (pattern, tg['name'], tg_intf))


    def verify_tg_ipv6_prefix(self,tg, exp_prefixes, tg_intf='eth1', present=True):
        self.step.genStep("Verifying IPv6 address starts with the prefixes '%s'on %s on the interface %s." %
                          (exp_prefixes, tg['name'], tg_intf))
        cmd = 'ifconfig %s' % (tg_intf)
        self.step.genInfo("Executing the cmd: %s" % cmd)
        cmd_op = tg['tgsess'].execute(cmd)
        self.step.genInfo("ifconfig output is: %s" % cmd_op)
        for prefix in exp_prefixes:
            start_with = 'inet6 ' + str(prefix.split(':')[0])
            if present:
                self.step.genInfo("Checking the %s interface %s has ipv6 ip starting with %s:" %
                                  (tg['name'], tg_intf, start_with.split(' ')[1]))
                assert_true(start_with in cmd_op, "No ipv6 ip starts with %s on %s interface %s " %
                            (start_with.split(' ')[1], tg['name'], tg_intf))
            else:
                self.step.genInfo("Checking the %s interface %s does not has ipv6 ip starting with %s:" %
                                  (tg['name'], tg_intf, start_with.split(' ')[1]))
                assert_true(start_with in cmd_op, "ipv6 ip starts with %s on %s interface %s present, but not expected"
                            % (start_with.split(' ')[1], tg['name'], tg_intf))

    def verify_cli_sh_rtadv(self, sp_sess, intf, exp_ra_conf):
        self.step.genStep("Verifying the RA configuration using the CLI sh rtadv %s config on %s." %
                          (intf, sp_sess.hostname))
        data = sp_sess.execute("sh rtadv %s config" % intf)
        self.step.genInfo("The CLI sh rtadv %s config output is: %s" % (intf, data))

        # Extracting values using regex
        interface_name = re.search(r"Interface Name: (\w+(\.\d+)?),", data).group(1)
        managed_flag = re.search(r"Managed Flag\s+:\s+(\w+)", data).group(1) == "Enabled"
        other_config_flag = re.search(r"Other Config Flag\s+:\s+(\w+)", data).group(1) == "Enabled"
        hop_limit = int(re.search(r"Current HOP Limit\s+:\s+(\d+)", data).group(1))
        min_interval = int(re.search(r"Minimum Time Interval\s+:\s+(\d+)", data).group(1))
        max_interval = int(re.search(r"Maximum Time Interval\s+:\s+(\d+)", data).group(1))
        reachable_time = int(re.search(r"Reachable Time\s+:\s+(\d+)", data).group(1))
        retrans_timer = int(re.search(r"Retransmission Timer\s+:\s+(\d+)", data).group(1))
        default_lifetime = int(re.search(r"Default Lifetime\s+:\s+(\d+)", data).group(1))
        default_preference = re.search(r"Default Preference\s+:\s+(\w+)", data).group(1)
        link_mtu = int(re.search(r"Link MTU\s+:\s+(\d+)", data).group(1))

        # Extracting prefix information
        prefix_pattern = re.compile(r"(\d+)\s+\|\s+([\w:\/]+)\s+\|\s+(\w+)\s+\|\s+(\w+)\s+\|\s+(\d+)\s+\|\s+(\d+)")
        prefix_matches = prefix_pattern.findall(data)

        # Preparing the dictionary
        ra_conf_cli = {
            'self': interface_name,
            'sendadv': True,
            'managedflag': managed_flag,
            'otherconfigflag': other_config_flag,
            'linkmtu': link_mtu,
            'maxinterval': max_interval,
            'mininterval': min_interval,
            'hoplimit': hop_limit,
            'routerpreference': default_preference,
            'routerdeflifetime': default_lifetime,
            'reachabletime': reachable_time,
            'retranstimer': retrans_timer
        }

        if prefix_matches:
            prefix_id = {}
            for match in prefix_matches:
                prefix_id[match[0]] = {
                    "self": int(match[0]),
                    "prefix": match[1],
                    "onlink": match[2] == "True",
                    "autonomous": match[3] == "True",
                    "prefixvalidlifetime": int(match[4]),
                    "prfrdlifetime": int(match[5])
                }
            ra_conf_cli['prefix_id'] = prefix_id

        assert_equal(ra_conf_cli, exp_ra_conf, "Expected RA configuration data after converting CLI output to dictionary "
                                               "on %s on %s is %s; expected ra config %s. Please check the parameters."
                     % (intf, sp_sess.hostname, ra_conf_cli, exp_ra_conf))

    def remove_tg_ip_based_on_ra_prefix(self, tg, ra_prefixes, intf='eth1'):
        ifconf_op = tg['tgsess'].execute("ifconfig %s" % intf)

        for prefix in ra_prefixes:
            prefix_start_with = prefix.split(':')[0]
            # Regular expression to match IPv6 address and prefix length
            match = re.search(r'inet6\s+(%s:[0-9a-fA-F:]+)\s+prefixlen\s+(\d+)' % prefix_start_with, ifconf_op)

            if match:
                ipv6_address = match.group(1)
                prefix_length = match.group(2)

                # Command to delete the IPv6 address
                delete_command = f"ip -6 addr del {ipv6_address}/{prefix_length} dev {intf}"

                self.step.genStep(f"Removing the IPv6 address: {ipv6_address}/{prefix_length} from the interface {intf} on {tg['name']}.")
                # Execute the command using the TG session
                tg['tgsess'].execute(delete_command)
            else:
                self.step.genInfo(f"IPv6 address starting with {prefix_start_with} not found on the interface {intf} on {tg['name']}.")

    def restore_deployment_using_rest(self, sp, deployment_payload):
        self.step.genStep("Restore %s deployment." % sp['name'])
        self.step.genInfo("Deployment data is: %s" % deployment_payload)
        appliancePostBySp(RestURL.DEPLOYMENT,deployment_payload, sp)

    def encode_preconfig_data(self, temp_file_path, temp_file, output_file_path, output_file):
        with open(os.path.join(temp_file_path, temp_file), "r") as file:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file.read().encode()).decode()

            with open(os.path.join(output_file_path, output_file), 'w') as fw:
                fw.write(encoded_string)

    def tearDown(self):
        try:
            self.cleanup()
            self.step.genInfo("Closing the SP sessions")
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genInfo("Closing the TG sessions")
            for tg in self.tgs:
                tg['tgsess'].close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
