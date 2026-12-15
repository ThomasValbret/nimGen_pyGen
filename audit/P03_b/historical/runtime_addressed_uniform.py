def addressed_uniform(seed, entity_uid, phenomenon_uid, occurrence):
    # Cosmetic labels must never be supplied as UID substitutes by the engine.
    payload=json.dumps([str(seed),str(entity_uid),str(phenomenon_uid),str(occurrence)],ensure_ascii=False,separators=(',',':')).encode()
    digest=hashlib.sha256(payload).digest()
    return Fraction(int.from_bytes(digest,'big'),2**256)

