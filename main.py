from pathlib import Path

import pandas as pd
import rdflib
from rdflib.namespace import DCTERMS, RDF, RDFS


CACAO = rdflib.Namespace("http://w3id.org/cacao/")
CACAO_RS = rdflib.Namespace(f"{CACAO}vocab/license/")
ODRL = rdflib.Namespace("http://www.w3.org/ns/odrl/2/")
PROFILE = rdflib.URIRef("https://w3id.org/cacao/profile/rights")
RULES = {
    "PERMISSIONS": (ODRL.permission, ODRL.Permission),
    "OBLIGATIONS": (ODRL.obligation, ODRL.Duty),
    "PROHIBITIONS": (ODRL.prohibition, ODRL.Prohibition),
}


def add_metadata(graph, policy, path):
    row = pd.read_csv(path, sep="\t").iloc[0]
    graph.add((policy, DCTERMS.title, rdflib.Literal(row["title"], lang="en")))
    graph.add((policy, RDFS.label, rdflib.Literal(row["label"], lang="en")))
    graph.add((policy, DCTERMS.description, rdflib.Literal(row["definition"], lang="en")))
    graph.add((policy, RDFS.seeAlso, rdflib.URIRef(row["seeAlso"])))


def add_rules(graph, policy, path, educational=False):
    actions = {category: [] for category in RULES}
    for row in pd.read_csv(path, sep="\t").itertuples():
        if row.RELEVANT == "YES":
            actions[row.CATEGORY].append(rdflib.URIRef(row.URI))

    for category, action_uris in actions.items():
        if not action_uris:
            continue
        predicate, rule_type = RULES[category]
        rule = rdflib.BNode()
        graph.add((policy, predicate, rule))
        graph.add((rule, RDF.type, rule_type))
        for action in action_uris:
            graph.add((rule, ODRL.action, action))
        if educational and category == "PERMISSIONS":
            constraint = rdflib.BNode()
            graph.add((rule, ODRL.constraint, constraint))
            graph.add((constraint, RDF.type, ODRL.Constraint))
            graph.add((constraint, ODRL.leftOperand, ODRL.purpose))
            graph.add((constraint, ODRL.operator, ODRL.eq))
            graph.add((constraint, ODRL.rightOperand, rdflib.Literal("Educational use", lang="en")))


def validate(graph):
    for policy in graph.subjects(RDF.type, ODRL.Policy):
        assert (policy, ODRL.profile, PROFILE) in graph
    for predicate, rule_type in RULES.values():
        for rule in graph.objects(None, predicate):
            assert (rule, RDF.type, rule_type) in graph
            assert any(graph.objects(rule, ODRL.action))


if __name__ == "__main__":
    graph = rdflib.Graph()
    graph.bind("cacao", CACAO)
    graph.bind("cacao-rs", CACAO_RS)
    graph.bind("dcterms", DCTERMS)
    graph.bind("odrl", ODRL)

    for directory in sorted(Path("licenses").iterdir()):
        if not directory.is_dir():
            continue
        identifier = "".join(
            character if character.isalnum() or character in "-_." else "_"
            for character in directory.name.replace(" ", "_")
        )
        policy = CACAO_RS[identifier]
        graph.add((policy, RDF.type, ODRL.Policy))
        graph.add((policy, ODRL.profile, PROFILE))
        add_metadata(graph, policy, directory / "description.tsv")
        add_rules(graph, policy, directory / "rules.tsv", directory.name == "InC-EDU 1.0")

    validate(graph)
    graph.serialize(destination="cacao-rs-vocab.ttl", format="turtle")
