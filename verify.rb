require "yaml"
cfg = YAML.safe_load(File.read("windows.yaml"))
groups = cfg.fetch("proxy-groups").map { |g| g.fetch("name") }
raise unless groups.uniq.size == 4
expected = File.read("routing.conf").split("[Rule]\n").last.split("[Host]").first.lines.map(&:strip).reject(&:empty?)
actual = []
cfg.fetch("rules").each do |line|
  kind, id, policy, flag = line.split(",")
  unless kind == "RULE-SET"
    actual << line.sub(/^MATCH,TAG主节点$/, "FINAL,PROXY")
    next
  end
  raise line unless (groups + ["DIRECT"]).include?(policy)
  p = cfg.fetch("rule-providers").fetch(id)
  raise id unless p["interval"] == 21600 && p["behavior"] == "classical"
  file = "sets/" + id.sub(/^route-/, "") + ".yaml"
  raise file unless p.fetch("url").end_with?("/main/" + file)
  YAML.safe_load(File.read(file)).fetch("payload").each do |r|
    key = r.sub(/^IP-CIDR6,/, "IP-CIDR,").sub(/^PROCESS-NAME,LINE.exe$/, "USER-AGENT,Line*")
    actual << [key, policy.sub("TAG主节点", "PROXY"), flag].compact.join(",")
  end
end
raise "Rule order or policy mismatch" unless expected == actual
puts "Checked #{actual.size} rules in both formats"
