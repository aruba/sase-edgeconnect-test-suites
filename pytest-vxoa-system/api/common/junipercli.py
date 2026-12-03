import logging
import time
from session import Session, ExceptionPxssh, LoginFailureException
logger = logging.getLogger(__name__)


class juniperCli(Session):
    def __init__(self, session=None, logfile=None, user=None, password=None, ssh_private_key=None):
        Session.__init__(self,session=session, logfile=logfile, user=user, password=password,  ssh_private_key=ssh_private_key)

    def connect(self,sessionobj=None, user=None, password=None, ssh_private_key=None):
        """
        root@vSRX1% cli
        root@vSRX1> show system license
        License usage:
                                         Licenses     Licenses    Licenses    Expiry
          Feature name                       used    installed      needed
          Virtual Appliance                     1            1           0    58 days

        Licenses installed:
          License identifier: E420588955
          License version: 4
          Software Serial Number: 20150625
          Customer ID: vSRX-JuniperEval
          Features:
            Virtual Appliance - Virtual Appliance
              count-down, Original validity: 60 days

        root@vSRX1>
        :param session:
        :return:
        """
        gotExc = 0
        try:
            logger.info(getTimestamp() +": Trying to log in to Juniper Device:" + str(sessionobj['mgmt_addr']))
            self.login(sessionobj['mgmt_addr'], sessionobj['login'], sessionobj['password'], auto_prompt_reset=False, login_timeout=10, terminal_type='dumb')
        except ExceptionPxssh as e:
            logger.error(getTimestamp() + ": login failed: %s" % str(e))
            gotExc = 1
        except:
            logger.error(getTimestamp() + ": login failed due to unknown error")
            gotExc = 1
        finally:
            if gotExc:
                raise LoginFailureException("Unable to login to: " + str(sessionobj['mgmt_addr']))

        # root@vSRX1%
        # root@vSRX1>
        # root@vSRX1#
        self.PROMPT = "[a-zA-Z0-9_\-()@]+[%#\>]"
        self.setwinsize(2048,2048) # prevent paging for less etc
        self.sendline("cli\r")
        self.prompt(5)

    def execute(self, cmd, timeout=5):
        logger.info(getTimestamp() + " Execute command: %s" % cmd)
        response = None
        response_len = 0
        self.sendline(cmd+'\r')
        while self.prompt(timeout):
            if len(self.before) > response_len:
                response_len = len(self.before)
                response = self.before
        #if response.strip().startswith(cmd):
        #    response = response[len(cmd)+1:]
        # remove leading and trailing newlines
        if response:
            response = response.strip("\r\n")
        logger.info(getTimestamp() + " Response: %s" % response)
        return response


def getTimestamp():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def configJuniperBGP(jp_sess, jp_bgp=[]):
    """
    set interfaces ge-0/0/1 unit 0 family inet address <redacted-ip>/24
    set protocols bgp group external-peers type external
    set protocols bgp group external-peers neighbor <redacted-ip> peer-as 110
    set protocols bgp group external-peers local-address <redacted-ip>
    set protocols bgp group external-peers export send-direct
    set policy-options policy-statement send-direct term local from protocol [direct local]
    set policy-options policy-statement send-direct term local then accept
    set policy-options policy-statement send-direct term static from protocol static
    set policy-options policy-statement send-direct term static then accept
    set policy-options policy-statement send-direct term default then reject
    set routing-options autonomous-system 111
    set routing-options router-id <redacted-ip>
    set routing-options static route <redacted-ip>/32 next-hop <redacted-ip>
    """
    logging.info("Trying to config BGP on vSRX.")
    jp_sess.execute("configure")
    jp_sess.execute("delete protocols bgp")
    time.sleep(2)
    list(map(lambda x: jp_sess.execute(x), jp_bgp))
    jp_sess.execute("commit", 15)
    time.sleep(5)
    jp_sess.execute("exit")

    logging.info("bgp config: after")
    jp_sess.execute("show configuration protocols bgp | no-more")
    return


def configJuniperRoute(jp_sess, jp_route=[]):
    """
    set routing-options autonomous-system 111
    set routing-options router-id <redacted-ip>
    set routing-options static route <redacted-ip>/32 next-hop <redacted-ip>
    """
    logging.info("Trying to config BGP on vSRX.")
    jp_sess.execute("configure")
    list(map(lambda x: jp_sess.execute(x), jp_route))
    jp_sess.execute("commit", 15)
    time.sleep(5)
    jp_sess.execute("exit")

    logging.info("show routing-options: after")
    jp_sess.execute("show configuration routing-options | no-more")
    return


def getJuniperBGP(jp_sess):
    """
    root@vSRX1> show configuration protocols | find bgp
    bgp {
        group external-peers {
            type external;
            local-address <redacted-ip>;
            export send-direct;
            neighbor <redacted-ip> {
                peer-as 110;
            }
        }
    }
    """
    logging.info("Get running BGP config on vSRX.")
    ret = jp_sess.execute("show configuration protocols bgp | no-more")
    return ret


def getJuniperRoute(jp_sess, protocol='', loops=6, interval=15):
    """
    root@vSRX1> show route protocol static | no-more

    inet.0: 13 destinations, 13 routes (13 active, 0 holddown, 0 hidden)
    + = Active Route, - = Last Active, * = Both

    0.0.0.0/0          *[Static/5] 4d 12:31:43
                        > to <redacted-ip> via ge-0/0/0.0
    <redacted-ip>/18      *[Static/5] 5d 06:03:27
                        > to <redacted-ip> via fxp0.0
    <redacted-ip>/32     *[Static/5] 1d 21:14:02
                        > to <redacted-ip> via fxp0.0
    <redacted-ip>/24      *[Static/5] 1d 17:45:47
                        > to <redacted-ip> via ge-0/0/1.0
    <redacted-ip>/24      *[Static/5] 4d 12:31:39
                        > to <redacted-ip> via ge-0/0/1.0
    <redacted-ip>/22     *[Static/5] 5d 06:03:27
                        > to <redacted-ip> via fxp0.0
    <redacted-ip>/32      *[Static/5] 5d 06:03:27
                        > to <redacted-ip> via fxp0.0

    :param jp_sess: Juniper Session
    :param protocol: Valid value should be bgp/direct/static/ospf
    :return:
        vr_routes: {
            'connected': [],
            'static': [],
            'bgp': []
        }
    """
    vr_routes = {
        'connected': [],
        'static': [],
        'bgp': [],
        'ospf': []
    }
    logging.info("Get vSRX %s route." % protocol)
    cmd = "show route | no-more"
    if protocol != '':
        cmd = "show route protocol %s | no-more" % protocol
    logging.info('Loop %s times in %s seconds interval to check and get juniper route' % (loops, interval))
    output_max = ''
    for num in range(0, loops):
        logging.info('Loop: %s/%s' % (num+1, loops))
        output_tmp = jp_sess.execute(cmd)
        if len(output_tmp) >= len(output_max):
            output_max = output_tmp
        logging.info("Sleep %s seconds and try again" % interval)
        time.sleep(interval)
    rows = output_max.splitlines()
    for i, row in enumerate(rows):
        if row:
            first_char = str(row.strip()[:1])
            if first_char.isdigit():
                route = [_f for _f in row.strip().split(' ') if _f][0]
                if 'Local' in row.strip() or 'Direct' in row.strip():
                    vr_routes['connected'].append(route)
                elif 'Static' in row.strip():
                    vr_routes['static'].append(route)
                elif 'BGP' in row.strip():
                    vr_routes['bgp'].append(route)
                elif 'OSPF' in row.strip():
                    vr_routes['ospf'].append(route)
    logging.info("vSRX route: %s" % vr_routes)
    return vr_routes


def getJuniperReceiveBGPRoute(jp_sess, nbr_ip):
    """
    root@vSRX1> show route receive-protocol bgp <redacted-ip> | no-more

    inet.0: 31 destinations, 37 routes (31 active, 0 holddown, 0 hidden)
      Prefix                  Nexthop              MED     Lclpref    AS path
      <redacted-ip>/32          <redacted-ip>                             110 112 ?
      <redacted-ip>/25           <redacted-ip>                             110 112 ?
    * <redacted-ip>/18           <redacted-ip>                             110 112 ?
      <redacted-ip>/24           <redacted-ip>                             110 112 ?
    * <redacted-ip>/24           <redacted-ip>                             110 112 ?
      <redacted-ip>/24           <redacted-ip>          50                 110 I
    * <redacted-ip>/24           <redacted-ip>          70                 110 I
    * <redacted-ip>/24           <redacted-ip>          50                 110 I
    * <redacted-ip>/24           <redacted-ip>          70                 110 I
    * <redacted-ip>/24           <redacted-ip>          50                 110 I
    * <redacted-ip>/24           <redacted-ip>          50                 110 I
    * <redacted-ip>/24           <redacted-ip>          50                 110 I
    * <redacted-ip>/24           <redacted-ip>          70                 110 I
      <redacted-ip>/24           <redacted-ip>          50                 110 I
    * <redacted-ip>/24           <redacted-ip>          70                 110 I
    * <redacted-ip>/24           <redacted-ip>          70                 110 I
    * <redacted-ip>/24           <redacted-ip>          70                 110 I
    * <redacted-ip>/32          <redacted-ip>          70                 110 I
    * <redacted-ip>/32          <redacted-ip>          70                 110 I
    * <redacted-ip>/32          <redacted-ip>          70                 110 I
    * <redacted-ip>/32          <redacted-ip>                             110 112 ?
    * <redacted-ip>/24        <redacted-ip>          50                 110 I
    * <redacted-ip>/24        <redacted-ip>          50                 110 I
      <redacted-ip>/32           <redacted-ip>                             110 112 ?

    """
    logging.info("Get receive route from bgp peer %s on vSRX." % nbr_ip)
    output = jp_sess.execute("show route receive-protocol bgp %s | no-more" % nbr_ip)
    rows = output.split("\r\n")
    ret = []
    for i,row in enumerate(rows):
        if row:
            first_char = str(row.strip()[:1])
            if first_char.isdigit():
                route = [_f for _f in row.strip().split(' ') if _f][0]
                ret.append(route)
            elif first_char in ['+', '-', '*']:
                route = [_f for _f in row.strip().split(' ') if _f][1]
                ret.append(route)
    logging.info("receive route: %s" % ret)
    return ret


def getJuniperAdvertiseBGPRoute(jp_sess, nbr_ip):
    """
    root@vSRX1> show route advertising-protocol bgp <redacted-ip> | no-more
    inet.0: 17 destinations, 20 routes (17 active, 0 holddown, 0 hidden)
      Prefix                  Nexthop              MED     Lclpref    AS path
    * 0.0.0.0/0               Self                                    I
    * <redacted-ip>/18           Self                                    I
    * <redacted-ip>/32          Self                                    I
    * <redacted-ip>/25           Self                                    I
    * <redacted-ip>/24           <redacted-ip>                             I
    * <redacted-ip>/24           <redacted-ip>                             I
    * <redacted-ip>/24           Self                                    I
    * <redacted-ip>/24           Self                                    I
    * <redacted-ip>/22          Self                                    I
    * <redacted-ip>/32           Self                                    I
    """
    logging.info("Get advertising route to bgp peer %s on vSRX." % nbr_ip)
    output = jp_sess.execute("show route advertising-protocol bgp %s | no-more" % nbr_ip)
    rows = output.split("\r\n")
    ret = []
    for i, row in enumerate(rows):
        is_route = str(row.strip()[:1]) in ['+', '-', '*']
        if is_route:
            route = [_f for _f in row.strip().split(' ') if _f][1]
            ret.append(route)
    logging.info("advertising route: %s" % ret)
    return ret
