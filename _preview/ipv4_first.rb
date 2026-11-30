# Preview tooling only. Loaded with RUBYOPT by _preview/preview.py.
#
# Some networks advertise IPv6 but cannot actually route it. Ruby 3.3 then
# waits on the IPv6 address and times out instead of falling back to IPv4
# (as browsers and curl do). This makes Ruby connect to a host's IPv4 address
# first. TLS certificate checks are unaffected: Ruby still verifies the
# certificate against the original host name.
require "socket"

module PreviewIPv4First
  def self.resolve(host)
    return host unless host.is_a?(String) && host !~ /\A[\d.:\[\]]+\z/
    addr = Addrinfo.getaddrinfo(host, nil, :INET, :STREAM).first
    addr ? addr.ip_address : host
  rescue SocketError
    host
  end

  def new(host, *rest, **kw)
    super(PreviewIPv4First.resolve(host), *rest, **kw)
  end

  def open(host, *rest, **kw)
    super(PreviewIPv4First.resolve(host), *rest, **kw)
  end
end

TCPSocket.singleton_class.prepend(PreviewIPv4First)
