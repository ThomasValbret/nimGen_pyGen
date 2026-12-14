"""Exact rational evaluation of frozen affine/piecewise-affine models.

No fitting, network access, environment randomness, or mutable global state.
Coefficients are decimal strings or rational strings. Bounds are checked after
serialization as well as before use. Determinism of fitting is a separate issue.
"""
from __future__ import annotations
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
from fractions import Fraction
import hashlib
import json


class ModelError(ValueError):
    pass


def number(value):
    if isinstance(value, bool):
        raise ModelError('Boolean supplied for numeric quantity')
    try:
        result = Fraction(str(value)) if not isinstance(value, Fraction) else value
    except (ValueError, ZeroDivisionError, TypeError) as exc:
        raise ModelError(f'Invalid finite number: {value!r}') from exc
    return result


def ratio(value):
    x=number(value)
    return str(x.numerator) if x.denominator==1 else f'{x.numerator}/{x.denominator}'


def decimal_text(value, precision=30):
    x=number(value)
    with localcontext() as ctx:
        ctx.prec=precision
        ctx.rounding=ROUND_HALF_EVEN
        return str(Decimal(x.numerator)/Decimal(x.denominator))


def validate_basis(inputs, basis):
    """Check the types needed by the cell-vertex domain certificate.

    A category indicator is defined only on a declared finite categorical
    support. In particular it cannot hide a point discontinuity in a numeric
    interval. Products are between distinct numeric features only.
    """
    for key,spec in inputs.items():
        if 'categories' in spec:
            categories=spec['categories']
            if not isinstance(categories,(list,tuple)) or not categories:
                raise ModelError(f'Nonempty categorical support required for {key}')
            try: unique=len(set(categories))==len(categories)
            except TypeError as exc:raise ModelError(f'Invalid categorical support for {key}') from exc
            if not unique:raise ModelError(f'Duplicate categories for {key}')
    for term in basis:
        kind=term.get('kind')
        if kind=='constant':continue
        if kind not in {'category','linear','hinge','product'}:
            raise ModelError(f'Unknown basis operation {kind}')
        feature=term.get('feature')
        if feature not in inputs:raise ModelError(f'Undeclared basis feature {feature}')
        if kind=='category':
            if 'categories' not in inputs[feature]:
                raise ModelError('Category basis requires a declared categorical input')
            if term.get('value') not in inputs[feature]['categories']:
                raise ModelError('Category basis value is outside the declared support')
            continue
        features=[feature]
        if kind=='product':
            other=term.get('other_feature')
            if other not in inputs:raise ModelError(f'Undeclared product feature {other}')
            if other==feature:raise ModelError('Repeated-variable products are not multi-affine')
            features.append(other)
        if any('categories' in inputs[key] for key in features):
            raise ModelError('Numeric basis operations require numeric inputs; categories need indicators')
        if number(term.get('scale','1'))<=0:raise ModelError('A feature scale must be positive')
        number(term.get('offset','0'))
        if kind=='hinge':number(term['knot'])
        if kind=='product':
            if number(term.get('other_scale','1'))<=0:raise ModelError('A feature scale must be positive')
            number(term.get('other_offset','0'))


def validate_witness(witness, inputs):
    """Validate complete intervention contexts and nonzero effect contracts."""
    expected=set(inputs)
    for side in ['before','after']:
        values=witness.get(side)
        if not isinstance(values,dict) or set(values)!=expected:
            raise ModelError('Witness before/after must supply exactly all declared inputs')
    kind=witness.get('kind')
    if kind=='effect':
        if number(witness['minimum_effect'])<=0:
            raise ModelError('Witness minimum_effect must be strictly positive')
        if number(witness.get('direction',1)) not in {Fraction(-1),Fraction(1)}:
            raise ModelError('Witness direction must be -1 or +1')
    elif kind=='threshold':
        number(witness['threshold'])
        if 'margin' in witness and number(witness['margin'])<=0:
            raise ModelError('Witness margin must be strictly positive')
    else:raise ModelError('Unknown witness kind')


def term_value(term, values):
    kind=term['kind']
    if kind=='constant': return Fraction(1)
    if kind=='category': return Fraction(values[term['feature']]==term['value'])
    x=number(values[term['feature']])
    scale=number(term.get('scale','1'))
    if scale<=0: raise ModelError('A feature scale must be positive')
    if kind=='linear': return (x-number(term.get('offset','0')))/scale
    if kind=='hinge': return max(Fraction(0),x-number(term['knot']))/scale
    if kind=='product':
        y=number(values[term['other_feature']])
        other_scale=number(term.get('other_scale','1'))
        if other_scale<=0:raise ModelError('A feature scale must be positive')
        return (x-number(term.get('offset','0')))*(y-number(term.get('other_offset','0')))/(scale*other_scale)
    raise ModelError(f'Unknown basis operation {kind}')


def evaluate(model, values):
    if model['kind']!='rational_regression':
        raise ModelError('Expected rational_regression model')
    validate_basis(model['inputs'],model['basis'])
    for key, spec in model['inputs'].items():
        if key not in values: raise ModelError(f'Missing input {key}')
        if 'categories' in spec:
            if values[key] not in spec['categories']:raise ModelError(f'Unsupported category for {key}')
            continue
        v=number(values[key])
        if spec.get('minimum') is not None and v<number(spec['minimum']):
            raise ModelError(f'{key} below declared algebraic/application domain')
        if spec.get('maximum') is not None and v>number(spec['maximum']):
            raise ModelError(f'{key} above declared application domain; extrapolation refused')
        if spec.get('strictly_positive') and v<=0: raise ModelError(f'{key} must be positive')
    if len(model['coefficients'])!=len(model['basis']):
        raise ModelError('Coefficient/basis mismatch')
    result=sum((number(c)*term_value(t,values) for c,t in zip(model['coefficients'],model['basis'])),Fraction(0))
    bounds=model.get('output_bounds')
    if bounds and not (number(bounds[0])<=result<=number(bounds[1])):
        raise ModelError('Frozen model violates output bounds; no silent clipping')
    return result


def addressed_uniform(seed, entity_uid, phenomenon_uid, occurrence):
    # Cosmetic labels must never be supplied as UID substitutes by the engine.
    payload=json.dumps([str(seed),str(entity_uid),str(phenomenon_uid),str(occurrence)],ensure_ascii=False,separators=(',',':')).encode()
    digest=hashlib.sha256(payload).digest()
    return Fraction(int.from_bytes(digest,'big'),2**256)


def _probabilities(probabilities):
    if not isinstance(probabilities,dict) or not probabilities:
        raise ModelError('A nonempty categorical probability vector is required')
    p={k:number(v) for k,v in probabilities.items()}
    if any(v<0 for v in p.values()):raise ModelError('Negative probability')
    if sum(p.values(),Fraction(0))!=1:
        raise ModelError('Categorical probabilities do not sum exactly to one')
    return p


def project_feasible(probabilities, allowed):
    """Explicit design KL projection after hard feasibility has been supplied.

    This is not an empirically identified effect of an intervention.
    It must not be used to turn mere disapproval into physical impossibility.
    """
    prior=_probabilities(probabilities)
    if set(allowed)!=set(prior):raise ModelError('Feasibility must be supplied for every declared category')
    if any(not isinstance(v,bool) for v in allowed.values()):raise ModelError('Feasibility masks must be boolean')
    p={k:v if allowed[k] else Fraction(0) for k,v in prior.items()}
    total=sum(p.values(),Fraction(0))
    if total<=0:raise ModelError('No supported feasible outcome; refine model or represent explicit failure')
    return {k:ratio(v/total) for k,v in p.items()}


def sample_table(model, context, seed, entity_uid, phenomenon_uid, occurrence, allowed=None):
    key=str(context)
    if key not in model['contexts']:
        raise ModelError(f'Missing conditioning context {key}; no zero/default population')
    probabilities=_probabilities(model['contexts'][key]['probabilities'])
    order=model.get('category_order')
    if not isinstance(order,(list,tuple)):
        raise ModelError('Category order must list the probability support exactly once')
    try:valid_order=len(set(order))==len(order) and set(order)==set(probabilities)
    except TypeError as exc:raise ModelError('Invalid category order') from exc
    if not valid_order:raise ModelError('Category order must list the probability support exactly once')
    if allowed is not None:probabilities=project_feasible(probabilities,allowed)
    u=addressed_uniform(seed,entity_uid,phenomenon_uid,occurrence)
    cumulative=Fraction(0)
    for label in order:
        cumulative+=number(probabilities[label])
        if u<cumulative:return label
    raise ModelError('Invalid categorical tail')


def sample_quantiles(models, parent_rank, seed, entity_uid, phenomenon_uid, occurrence):
    # Piecewise-linear inverse-CDF interpolation is an explicit design closure.
    # It is not a uniquely identified empirical conditional distribution.
    points=[(Fraction(0),Fraction(0))]
    for p,m in models:
        points.append((number(p),evaluate(m,{'parent_rank':parent_rank})))
    points.append((Fraction(1),Fraction(100)))
    if any(p1>=p2 or y1>y2 for (p1,y1),(p2,y2) in zip(points,points[1:])):
        raise ModelError('Crossed quantile models')
    u=addressed_uniform(seed,entity_uid,phenomenon_uid,occurrence)
    for (p0,y0),(p1,y1) in zip(points,points[1:]):
        if u<=p1:return y0+(y1-y0)*(u-p0)/(p1-p0)
    raise ModelError('Invalid quantile model')


def witnesses_hold(model, witnesses):
    results=[]
    for w in witnesses:
        validate_witness(w,model['inputs'])
        a=evaluate(model,w['before']); b=evaluate(model,w['after'])
        if w['kind']=='threshold':
            threshold=number(w['threshold'])
            ok=(a>=threshold)!=(b>=threshold)
        elif w['kind']=='effect':
            ok=number(w.get('direction',1))*(b-a)>=number(w['minimum_effect'])
        else: raise ModelError('Unknown witness kind')
        results.append({'id':w['id'],'passed':ok,'before':ratio(a),'after':ratio(b)})
    return results

